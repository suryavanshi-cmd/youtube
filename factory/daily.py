"""Daily cloud queue for the शून्य ते AI series (used by .github/workflows/daily-video.yml).

    python -m factory.daily next                  -> prints key=value lines for $GITHUB_OUTPUT
    python -m factory.daily set-flags <id>        -> sets rights_confirmed + synthetic_media_reviewed
                                                     (only under the owner's standing yes: repo variable AUTO_FLAGS=yes)
    python -m factory.daily mark <id> <status|-> [--r2-key K] [--youtube-id Y]   (- keeps the status)
    python -m factory.daily status                -> table of the queue

No network, no secrets, never uploads.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "factory" / "daily_queue.json"
STATUSES = {"todo", "scripted", "built", "uploaded", "failed", "skipped"}


def load(path: Path = QUEUE) -> dict:
    q = json.loads(path.read_text(encoding="utf-8"))
    ids = [i["id"] for i in q["items"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate ids in daily queue")
    for i in q["items"]:
        if i.get("status", "todo") not in STATUSES:
            raise ValueError(f"bad status {i.get('status')!r} for {i['id']}")
    return q


def save(q: dict, path: Path = QUEUE) -> None:
    path.write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


SCHEDULE = ROOT / "factory" / "schedule.json"


def scheduled_ids(path: Path = SCHEDULE) -> set[str]:
    """Ids already in the cloud factory's schedule.json (built by daily-factory.yml, not written again)."""
    if not path.is_file():
        return set()
    return {str(i.get("id")) for i in json.loads(path.read_text(encoding="utf-8")).get("queue", [])}


def next_item(q: dict, skip: set[str] | None = None) -> dict | None:
    """First item still to make. A 'scripted' item (brief written, build failed) is retried before new topics.
    Ids in `skip` (already in factory/schedule.json) are left to the cloud factory."""
    skip = skip or set()
    for want in ("scripted", "todo"):
        for i in q["items"]:
            if i.get("status", "todo") == want and i["id"] not in skip:
                return i
    return None


def prev_next(q: dict, item: dict) -> tuple[dict | None, dict | None]:
    items = q["items"]
    k = items.index(item)
    return (items[k - 1] if k > 0 else None), (items[k + 1] if k + 1 < len(items) else None)


def brief_path(item_id: str) -> Path:
    return ROOT / "explainers" / item_id / "brief.json"


def set_flags(item_id: str) -> None:
    p = brief_path(item_id)
    b = json.loads(p.read_text(encoding="utf-8"))
    b["rights_confirmed"] = True
    b["synthetic_media_reviewed"] = True
    p.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mark(q: dict, item_id: str, status: str, **extra) -> dict:
    if status != "-" and status not in STATUSES:
        raise ValueError(f"unknown status {status}")
    for i in q["items"]:
        if i["id"] == item_id:
            if status != "-":
                i["status"] = status
            i["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            i.update({k: v for k, v in extra.items() if v})
            return i
    raise KeyError(item_id)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m factory.daily")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("next")
    sub.add_parser("status")
    f = sub.add_parser("set-flags"); f.add_argument("id")
    m = sub.add_parser("mark"); m.add_argument("id"); m.add_argument("status")
    m.add_argument("--r2-key", default=""); m.add_argument("--youtube-id", default="")
    a = ap.parse_args(argv)

    q = load()
    if a.cmd == "next":
        item = next_item(q, skip=scheduled_ids())
        if not item:
            print("found=false")
            return 0
        prev, nxt = prev_next(q, item)
        print("found=true")
        print(f"id={item['id']}")
        print(f"part={item['part']}")
        print(f"topic={item['topic']}")
        print(f"prev_topic={prev['topic'] if prev else ''}")
        print(f"next_topic={nxt['topic'] if nxt else ''}")
        print(f"has_brief={'true' if brief_path(item['id']).is_file() else 'false'}")
    elif a.cmd == "status":
        for i in q["items"]:
            print(f"{i['part']:>3}  {i.get('status', 'todo'):<9} {i['id']}")
    elif a.cmd == "set-flags":
        set_flags(a.id)
    elif a.cmd == "mark":
        mark(q, a.id, a.status, r2_key=a.r2_key, youtube_id=a.youtube_id)
        save(q)
    return 0


if __name__ == "__main__":
    sys.exit(main())
