#!/usr/bin/env python3
"""Offline request planner and incremental Reel review. Never contacts Instagram."""

import argparse
import json
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

from reel_store import read_json, run_id, save_snapshot, watchlist
from rank_reels import (
    METRICS,
    MIN_BASELINE,
    find_outliers,
    group_reels,
    metric_value,
    timestamp,
)


def fixture(row):
    demo = row.get("demo")
    enabled = demo.get("enabled") if isinstance(demo, dict) else demo
    return bool(enabled or (row.get("source") or {}).get("method") == "demo_fixture")


def remember_date(dates, item):
    code = item.get("shortcode")
    date = item.get("created_at") or item.get("date")
    if code and timestamp(date):
        source = item.get("date_source") or item.get("source") or {}
        dates[code] = (date, {k: source.get(k) for k in ("url", "observed_at")})


class History:
    def __init__(self, workspace, before=None):
        self.by_creator = defaultdict(dict)
        self.seen = set()
        self.details = {}
        self.dates = {}
        self.shortlisted = {}
        files = (workspace / "runs").glob("*.json")
        # Snapshot filenames are UTC ISO run IDs. Stream them in order so the
        # same Reel's old pages don't accumulate in memory across daily scans.
        for path in sorted(files):
            run = read_json(path)
            run_id(run)
            if fixture(run) or (before and timestamp(run["observed_at"]) >= before):
                continue
            pages = [p for p in run["pages"] if not fixture(p)]
            grouped = group_reels(pages)
            for creator, posts in grouped.items():
                for post in posts.values():
                    code = post.get("shortcode")
                    if not code:
                        continue
                    self.seen.add(code)
                    remember_date(self.dates, post)
                    prior = self.by_creator[creator].get(code)
                    when = timestamp(post["source"].get("observed_at"))
                    if prior:
                        last = timestamp(prior["source"].get("observed_at"))
                        if last and (not when or when <= last):
                            continue
                        del self.by_creator[creator][code]
                    self.by_creator[creator][code] = post
            for item in run.get("details", []):
                if not fixture(item) and item.get("shortcode"):
                    code = item["shortcode"]
                    self.seen.add(code)
                    self.details[code] = item
                    remember_date(self.dates, item)
            for item in run.get("shortlist", []):
                code = item["shortcode"]
                post = grouped.get(item["creator"].lower(), {}).get(code)
                if post:
                    self.shortlisted[code] = metric_value(post, METRICS["interactions"])

    def plan(self, creators):
        calls = []
        for creator in watchlist(creators):
            count = sum(
                metric_value(p, METRICS["interactions"]) is not None
                for p in self.by_creator[creator].values()
            )
            calls.append(
                dict(
                    username=creator,
                    include="reels",
                    max_age=0,
                    limit=12 if count >= MIN_BASELINE + 1 else 24,
                )
            )
        return calls


def enrich(post, dates):
    code = post.get("shortcode")
    if code in dates and not post.get("created_at"):
        post["created_at"], post["date_source"] = dates[code]


def prior_peers(history, grouped, observed, dates):
    for creator, current in grouped.items():
        if not current or len(current) >= 24:
            continue
        pool = []
        for code, saved in history.by_creator[creator].items():
            when = timestamp(saved["source"].get("observed_at"))
            if (
                code not in current
                and when
                and timedelta(0) < observed - when <= timedelta(days=90)
            ):
                pool.append((when, saved))
        pool.sort(key=lambda pair: pair[0], reverse=True)
        for _, saved in pool[: 24 - len(current)]:
            post = dict(saved)
            enrich(post, dates)
            yield dict(
                profile={"username": creator}, source=post.pop("source"), posts=[post]
            )


def decision(history, creator, post):
    code = post.get("shortcode")
    if not code:
        return "missing_shortcode"
    if code not in history.seen:
        return "new"
    if code not in history.shortlisted:
        return "known"
    last = history.by_creator[creator].get(code, {})
    previous = metric_value(last, METRICS["interactions"])
    current = metric_value(post, METRICS["interactions"])
    featured = history.shortlisted[code]
    if previous is not None and current is not None and featured is not None:
        reference = max(previous, featured)
        if current >= max(reference * 1.5, reference + 25):
            return "resurgent"
    return "already_featured"


def review(workspace, run):
    run_id(run)
    if fixture(run) or any(fixture(p) for p in run["pages"] + run.get("details", [])):
        raise ValueError("Keep demo fixtures outside live refreshes")
    observed = timestamp(run["observed_at"])
    history = History(workspace, before=observed)
    dates = history.dates.copy()
    attempted = set(run.get("detail_attempts", []))
    for item in run.get("details", []):
        attempted.add(item["shortcode"])
        remember_date(dates, item)
    for page in run["pages"]:
        for post in page.get("posts") or []:
            enrich(post, dates)
    grouped = group_reels(run["pages"])
    run["baseline_pages"] = list(prior_peers(history, grouped, observed, dates))
    result = find_outliers(
        run["pages"],
        min_multiple=run.get("min_multiple", 2),
        baseline_pages=run["baseline_pages"],
    )
    codes = {
        post["shortcode"]
        for rows in grouped.values()
        for post in rows.values()
        if post.get("shortcode")
    }
    result["new"] = sorted(codes - history.seen)
    result["previously_seen"] = len(codes & history.seen)
    result["baseline_only"] = len(run["baseline_pages"])
    result["saved_details"] = {
        code: {key: item.get(key) for key in ("created_at", "caption", "source")}
        for code, item in history.details.items()
        if code in codes
    }
    # Keep all scores for audit. Only unique new candidates can incur a detail charge.
    targets = {}
    eligible = set()
    for comparison in ("dated_outliers", "sample_outliers"):
        for bucket in result[comparison].values():
            for row in bucket:
                code = row["shortcode"]
                state = decision(history, row["creator"], row)
                row["status"] = state
                if code in history.shortlisted:
                    prior = history.by_creator[row["creator"]].get(code, {})
                    row["previous_interactions"] = metric_value(
                        prior, METRICS["interactions"]
                    )
                    row["featured_interactions"] = history.shortlisted[code]
                if state in ("new", "known", "resurgent"):
                    eligible.add((row["creator"], code))
                if state == "new" and row["url"] and code not in attempted:
                    targets.setdefault(code, row["url"])
    result["remaining_detail_budget"] = max(0, 5 - len(attempted))
    result["detail_candidates"] = targets if result["remaining_detail_budget"] else {}
    return result, eligible


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("plan").add_argument("creators", nargs="*")
    for name in ("review", "save"):
        commands.add_parser(name).add_argument("run", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    try:
        if args.action == "plan":
            creators = (
                args.creators or read_json(workspace / "watchlist.json")["creators"]
            )
            result = History(workspace).plan(creators)
        else:
            run = read_json(args.run)
            result, eligible = review(workspace, run)
            if args.action == "save":
                if not isinstance(run.get("profiles"), list):
                    raise ValueError("Include profile attempts and credits before saving")
                codes = set()
                for row in run.get("shortlist", []):
                    key = (row["creator"], row["shortcode"])
                    if key not in eligible or key[1] in codes:
                        raise ValueError(
                            f"Duplicate or ineligible shortlist entry: {key}"
                        )
                    codes.add(key[1])
                result = {"snapshot": str(save_snapshot(workspace, run))}
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"Cannot prepare refresh: {error}\n")


if __name__ == "__main__":
    main()
