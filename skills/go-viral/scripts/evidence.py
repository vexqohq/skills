"""Index local read-only captures, flag partial reads, and diff Reddit post IDs."""

import argparse
import csv
import json
from pathlib import Path


def entries(path):
    seen = set()
    with path.open(encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            row = json.loads(line)
            if not row["id"] or row["id"] in seen:
                raise ValueError(f"Missing or duplicate call ID in {path}")
            seen.add(row["id"])
            yield row


def reddit_diff(row, history):
    data = row.get("data") or {}
    if row["tool"] not in ("search_reddit", "get_reddit_subreddit_posts"):
        return None
    if (
        row.get("error")
        or (data.get("demo") or {}).get("enabled")
        or "posts" not in data
    ):
        return None
    key = json.dumps([row["tool"], row["args"]], sort_keys=True)
    posts = {str(p["id"]): p["url"] for p in data["posts"] if p.get("id")}
    known = history.get(key)
    new = (
        None
        if known is None
        else [url for pid, url in posts.items() if pid not in known]
    )
    result = {
        "id": row["id"],
        "args": row["args"],
        "partial": data.get("partial"),
        "rows": len(data["posts"]),
        "missing_ids": sum(not p.get("id") for p in data["posts"]),
        "unique": len(posts),
        "previously_seen": None if new is None else len(posts) - len(new),
        "new_to_sample": new,
    }
    # Empty or unusable responses never establish a baseline or erase prior IDs.
    if posts:
        history.setdefault(key, set()).update(posts)
    return result


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def summarize(path, previous):
    history, changes, index, unknown = {}, [], [], []
    total = 0
    for old in previous:
        if old.resolve() == path.resolve():
            raise ValueError("Current file cannot also be history")
        for row in entries(old):
            reddit_diff(row, history)
    for row in entries(path):
        data = row.get("data") or {}
        charge = (data.get("credits") or {}).get("used", row.get("charged"))
        if charge is None:
            unknown.append(row["id"])
        elif type(charge) is not int or charge < 0:
            raise ValueError(f"Invalid charge on {row['id']}")
        else:
            total += charge
        source = data.get("source") or {}
        url = source.get("url") or data.get("ad_library_url") or row["args"].get("url")
        status = "error" if row.get("error") else "ok"
        if (data.get("demo") or {}).get("enabled"):
            status = "demo"
        elif data.get("partial"):
            status = "partial"
        index.append(
            [
                row["id"],
                row["tool"],
                json.dumps(row["args"], ensure_ascii=False),
                source.get("observed_at") or row.get("observed_at"),
                status,
                data.get("stopping_reason") or row.get("error"),
                charge,
                url,
            ]
        )
        delta = reddit_diff(row, history)
        if delta:
            changes.append(delta)
    with path.with_name("sources.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "id",
                "tool",
                "arguments",
                "observed",
                "status",
                "reason",
                "credits",
                "source",
            ]
        )
        writer.writerows(map(safe_cell, record) for record in index)
    return {"known_credits": total, "unknown_charges": unknown, "reddit": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calls", type=Path)
    parser.add_argument("--previous", action="append", type=Path, default=[])
    args = parser.parse_args()
    summary = summarize(args.calls, args.previous)
    output = args.calls.with_name("summary.json")
    output.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(output)


if __name__ == "__main__":
    main()
