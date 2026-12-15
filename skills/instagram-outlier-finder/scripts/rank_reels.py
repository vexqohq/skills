#!/usr/bin/env python3
"""Screen bounded Vexqo Instagram Reel samples for engagement outliers."""

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

METRICS = {"interactions": ("likes", "comments"), "likes_only": ("likes",)}
MIN_BASELINE = 6
MIN_MEDIAN = 5
MIN_ACTIONS = 25
MIN_MULTIPLE = 2


def timestamp(value):
    if not isinstance(value, str):
        return None
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def metric_value(post, fields):
    metrics = post.get("metrics") or {}
    total = 0
    for field in fields:
        count = metrics.get(field)
        if type(count) is not int or count < 0:
            return None
        total += count
    return total


def uses_rounded_count(post, fields):
    precision = post.get("metrics_precision") or {}
    return any(precision.get(field) == "rounded" for field in fields)


def score(candidate, peers):
    for metric, fields in METRICS.items():
        value = metric_value(candidate, fields)
        if value is None:
            continue
        comparable = [
            (post, count)
            for post in peers
            if (count := metric_value(post, fields)) is not None
        ]
        if len(comparable) < MIN_BASELINE:
            continue
        baseline = median(count for _, count in comparable)
        if (
            baseline < MIN_MEDIAN
            or value < MIN_ACTIONS
            or value < MIN_MULTIPLE * baseline
        ):
            return None
        rounded = uses_rounded_count(candidate, fields) or any(
            uses_rounded_count(post, fields) for post, _ in comparable
        )
        return {
            "metric": metric,
            "value": value,
            "baseline_median": baseline,
            "baseline_size": len(comparable),
            "multiple": value / baseline,
            "rounded_input": rounded,
        }
    return None


def group_reels(pages):
    creators = defaultdict(dict)
    for page in pages:
        profile = page["profile"]
        creator = profile["username"].lower()
        reels = creators[creator]
        for post in page.get("posts") or []:
            key = post.get("shortcode") or post.get("id") or post.get("url")
            if key:
                reels.setdefault(key, {**post, "source": page.get("source") or {}})
    return creators


def find_outliers(pages):
    dated_results = {metric: [] for metric in METRICS}
    sample_results = {metric: [] for metric in METRICS}
    coverage = {}
    for creator, posts_by_id in group_reels(pages).items():
        posts = list(posts_by_id.values())
        dates = [timestamp(post.get("created_at")) for post in posts]
        dated_posts = [
            (post, date) for post, date in zip(posts, dates) if date is not None
        ]
        coverage[creator] = {
            "reels": len(posts),
            "dated": len(dated_posts),
            "likes_and_comments": sum(
                metric_value(post, METRICS["interactions"]) is not None
                for post in posts
            ),
            "likes": sum(
                metric_value(post, METRICS["likes_only"]) is not None for post in posts
            ),
        }
        for candidate, date in zip(posts, dates):
            sample_peers = [post for post in posts if post is not candidate]
            add_outlier(sample_results, candidate, sample_peers, creator)
            observed = timestamp(candidate["source"].get("observed_at"))
            if (
                date
                and observed
                and timedelta(days=2) <= observed - date <= timedelta(days=14)
            ):
                earliest = date - timedelta(days=90)
                dated_peers = [
                    post
                    for post, peer_date in dated_posts
                    if earliest <= peer_date < date
                ]
                add_outlier(dated_results, candidate, dated_peers, creator)

    for results in (dated_results, sample_results):
        for rows in results.values():
            rows.sort(
                key=lambda row: (
                    -row["multiple"],
                    -row["value"],
                    row["creator"],
                    row["url"] or "",
                )
            )
    return {
        "coverage": coverage,
        "dated_outliers": dated_results,
        "sample_outliers": sample_results,
    }


def add_outlier(results, candidate, peers, creator):
    ranking = score(candidate, peers)
    if ranking is None:
        return
    results[ranking["metric"]].append(
        {
            "creator": creator,
            "id": candidate.get("id"),
            "url": candidate.get("url"),
            "shortcode": candidate.get("shortcode"),
            "created_at": candidate.get("created_at"),
            "metrics": candidate.get("metrics"),
            "metrics_precision": candidate.get("metrics_precision"),
            "source": candidate["source"],
            **ranking,
        }
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", nargs="?", type=Path, help="JSON file of reel listing responses"
    )
    args = parser.parse_args()
    if args.input:
        with args.input.open(encoding="utf-8") as source:
            pages = json.load(source)
    else:
        pages = json.load(sys.stdin)
    json.dump(find_outliers(pages), sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
