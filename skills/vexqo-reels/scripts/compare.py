"""Audit a comments comparison in a saved Vexqo Reel run. No network access."""

import argparse, json, statistics
from pathlib import Path


def ok(x):
    return type(x) is int and x >= 0


def creator(page):
    name = page.get("handle") or (page.get("profile") or {}).get("username")
    if not name:
        raise ValueError("Every page needs handle or profile.username")
    return name.lstrip("@").lower()


def compare(run, code):
    hits = [
        (p, x) for p in run["pages"] for x in p["posts"] if x.get("shortcode") == code
    ]
    if not hits:
        raise ValueError("Reel missing from listings")
    creators = {creator(p) for p, x in hits}
    if len(creators) != 1:
        raise ValueError("Shared Reel. Choose one creator explicitly.")
    handle = creators.pop()
    sample = {}
    for p in run["pages"]:
        if creator(p) != handle:
            continue
        for x in p["posts"]:
            k = x.get("shortcode")
            n = (x.get("metrics") or {}).get("comments")
            if k and ok(n):
                if k in sample and sample[k] != n:
                    raise ValueError(
                        "Conflicting repeated listing. Choose one snapshot."
                    )
                sample[k] = n
    listed = sample.pop(code, None)
    details = [d for d in run.get("details", []) if d.get("shortcode") == code]
    if len(details) > 1:
        raise ValueError("Choose one detail observation.")
    d = details[0] if details else {}
    n = (d.get("metrics") or {}).get("comments")
    basis = "detail" if ok(n) else "listing"
    if basis == "listing":
        n = listed
    if not ok(n) or not sample:
        raise ValueError("Missing comments or no comparisons")
    values = sorted(sample.values())
    median = statistics.median(values)
    flags = []
    if len(values) < 10:
        flags.append("small sample")
    if median < 10:
        flags.append("low baseline")
    if median == 0:
        flags.append("zero median, ratio undefined")
    if listed != n:
        flags.append("detail differs from listing")
    if basis == "listing":
        flags.append("listing only, may be rounded")
    return dict(
        observed=run.get("observed_at"),
        creator=handle,
        shortcode=code,
        url="https://www.instagram.com/p/" + code + "/",
        date=d.get("date"),
        comments=n,
        basis=basis,
        listed=listed,
        others=len(values),
        sorted_comments=values,
        median=median,
        ratio=round(n / median, 2) if median else None,
        extra_comments=n - median,
        flags=flags,
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("run", type=Path)
    a.add_argument("codes", nargs="+")
    args = a.parse_args()
    run = json.loads(args.run.read_text())
    print(json.dumps([compare(run, c) for c in args.codes], indent=2))
