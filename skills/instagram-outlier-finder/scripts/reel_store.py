"""Private watchlist and immutable Instagram scan snapshots."""

import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from rank_reels import timestamp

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


def save_snapshot(workspace, run):
    history = workspace / "runs"
    history.mkdir(parents=True, exist_ok=True)
    snapshot = history / (run_id(run).replace(":", "-") + ".json")
    if snapshot.exists():
        if read_json(snapshot) != run:
            raise ValueError("A different snapshot already uses this run ID")
    else:
        write_json(snapshot, run)
    return snapshot
