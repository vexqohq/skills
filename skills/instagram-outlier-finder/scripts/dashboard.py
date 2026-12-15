#!/usr/bin/env python3
"""Maintain a local watchlist, saved Vexqo runs and a standalone dashboard."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from rank_reels import find_outliers, timestamp

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "dashboard.html"
HANDLE = re.compile(r"[a-z0-9._]{1,30}")
RUN_ID = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z")


def username(value):
    value = value.strip().lower()
    if "://" in value:
        url = urlsplit(value)
        if url.scheme != "https" or url.netloc not in {
            "instagram.com",
            "www.instagram.com",
        }:
            raise ValueError(f"Expected an Instagram profile URL: {value}")
        value = url.path.strip("/")
    value = value.removeprefix("@")
    if not HANDLE.fullmatch(value) or value in {
        "p",
        "reel",
        "reels",
        "stories",
        "explore",
    }:
        raise ValueError(f"Invalid Instagram username: {value}")
    return value


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_atomic(path, data):
    # A reader sees either the previous snapshot or the complete replacement.
    with NamedTemporaryFile(
        dir=path.parent, encoding="utf-8", mode="w", delete=False
    ) as pending:
        staged = Path(pending.name)
        try:
            pending.write(data)
            pending.close()
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)


def write_json(path, value):
    write_atomic(
        path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )


def watchlist(values):
    if not isinstance(values, list) or not all(
        isinstance(value, str) for value in values
    ):
        raise ValueError("watchlist.json needs a creators array of Instagram usernames")
    return list(dict.fromkeys(username(value) for value in values))


def run_id(run):
    value = run.get("id", "")
    if (
        not RUN_ID.fullmatch(value)
        or not timestamp(value)
        or not timestamp(run.get("observed_at"))
    ):
        raise ValueError(
            "Use a UTC ISO timestamp as the run ID and supply an observation time"
        )
    return value


def credits(entries):
    counts = [row.get("credits") for row in entries]
    return (
        sum(counts)
        if all(type(count) is int and count >= 0 for count in counts)
        else None
    )


def dashboard_run(run):
    rankings = find_outliers(run["pages"])
    profile_rows = [
        dict(row, **rankings["coverage"].get(row["creator"], {}))
        for row in run["profiles"]
    ]
    detail_rows = {row["shortcode"]: row for row in run.get("details", [])}
    reels = defaultdict(dict)
    for page in run["pages"]:
        creator = page["profile"]["username"].lower()
        for post in page.get("posts") or []:
            key = post.get("shortcode") or post.get("id") or post.get("url")
            if not key:
                continue
            row = {
                field: post.get(field)
                for field in (
                    "shortcode",
                    "url",
                    "metrics",
                    "metrics_precision",
                    "created_at",
                )
            }
            row.update(
                creator=creator,
                detail=detail_rows.get(post.get("shortcode")),
                source=page.get("source"),
            )
            reels[creator].setdefault(key, row)

    flags = {}
    for comparison, groups in (
        ("sample", rankings["sample_outliers"]),
        ("dated", rankings["dated_outliers"]),
    ):
        flags[comparison] = [row for rows in groups.values() for row in rows]
    for comparison, rows in flags.items():
        for row in rows:
            key = row.get("shortcode") or row.get("id") or row.get("url")
            record = reels[row["creator"]].get(key)
            if record is not None:
                record[comparison] = {
                    field: row[field]
                    for field in (
                        "metric",
                        "baseline_median",
                        "baseline_size",
                        "multiple",
                        "rounded_input",
                    )
                }

    shortlist = []
    for selection in run.get("shortlist", []):
        post = reels[selection["creator"]][selection["shortcode"]]
        shortlist.append({**post, **selection})
    listing_credits = credits(run["profiles"])
    detail_credits = credits(detail_rows.values())
    total = (
        listing_credits + detail_credits
        if listing_credits is not None and detail_credits is not None
        else None
    )
    pack = run.get("pricing") or {}
    usd = (
        total * pack["usd"] / pack["credits"]
        if total is not None and pack.get("credits") and pack.get("usd") is not None
        else None
    )
    return {
        "id": run_id(run),
        "observed_at": run["observed_at"],
        "demo": run.get("demo", False),
        "profiles": profile_rows,
        "reels": [post for listing in reels.values() for post in listing.values()],
        "shortlist": shortlist,
        "ideas": run.get("ideas", []),
        "counts": {mode: len(rows) for mode, rows in flags.items()},
        "usage": {
            "listing": listing_credits,
            "details": detail_credits,
            "total": total,
            "usd": usd,
            "pricing": pack,
        },
    }


def render(workspace, creators):
    snapshots = [
        dashboard_run(read_json(file)) for file in (workspace / "runs").glob("*.json")
    ]

    def observed_at(run):
        parsed = timestamp(run["observed_at"])
        if parsed is None:
            raise ValueError("Invalid run observation time")
        return parsed

    snapshots.sort(key=observed_at, reverse=True)
    data = {"workspace": str(workspace), "creators": creators, "runs": snapshots}
    # Escape script end tags in public source content before embedding JSON.
    encoded = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).replace("<", "\\u003c")
    target = workspace / "index.html"
    write_atomic(
        target,
        TEMPLATE.read_text(encoding="utf-8").replace("@@DASHBOARD_DATA@@", encoded, 1),
    )
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    command = parser.add_subparsers(dest="action", required=True)
    command.add_parser("render")
    command.add_parser("add-creator").add_argument("creators", nargs="+")
    for action in ("save-run", "set-watchlist"):
        command.add_parser(action).add_argument("source", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    config = workspace / "watchlist.json"
    try:
        creators = watchlist(read_json(config)["creators"]) if config.exists() else []
        if args.action == "add-creator":
            creators = watchlist(creators + args.creators)
            write_json(config, {"creators": creators})
        elif args.action == "set-watchlist":
            creators = watchlist(read_json(args.source)["creators"])
            write_json(config, {"creators": creators})
        elif args.action == "save-run":
            run = read_json(args.source)
            dashboard_run(run)
            history = workspace / "runs"
            history.mkdir(exist_ok=True)
            snapshot = history / (run_id(run).replace(":", "-") + ".json")
            if snapshot.exists():
                if read_json(snapshot) != run:
                    raise ValueError("A different snapshot already uses this run ID")
            else:
                write_json(snapshot, run)
        print(render(workspace, creators))
    except (ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Unable to update dashboard: {error}\n")


if __name__ == "__main__":
    main()
