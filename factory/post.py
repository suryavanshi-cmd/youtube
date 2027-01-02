"""Post a finished video from Cloudflare R2 to one account (spec 008).

  python -m factory.post video-url --brief <id>                      # temporary https link to the MP4
  python -m factory.post instagram --channel <id> --brief <id>       # dry run
  python -m factory.post instagram --channel <id> --brief <id> --approve-publish

Each run touches one account and writes nothing to the repository, so several accounts can post at the same time.
"""
from __future__ import annotations

import argparse
import json
import os

from explainer import instagram, storage
from explainer.paths import ROOT

from . import cloud_scheduler, tokens


def video_url(brief_id: str, ledger: dict, channel: str | None = None) -> str:
    for e in reversed(ledger.get("entries", [])):
        if e.get("id") == brief_id and e.get("r2_key") and channel in (None, e.get("channel")):
            return storage.presign_r2_get(e["r2_key"])
    where = f" for {channel}" if channel else ""
    raise SystemExit(f"No video of '{brief_id}'{where} in Cloudflare R2. Build it with the factory first.")


def account_id(token: str, user_id: str) -> str:
    return user_id or str(instagram._graph_request("GET", f"{tokens.graph_base(token)}/me", {"fields": "user_id"}, token)["user_id"])


def already_posted(token: str, user_id: str, caption: str) -> bool:
    """Instagram itself is the record, so parallel runs need no shared file."""
    recent = instagram._graph_request("GET", f"{tokens.graph_base(token)}/{user_id}/media",
                                      {"fields": "caption", "limit": "50"}, token)
    return any((m.get("caption") or "").strip() == caption.strip() for m in recent.get("data", []))


def post_instagram(channel_id: str, brief_id: str, caption: str, approve: bool) -> dict:
    channel = next((c for c in tokens.load_channels() if c["id"] == channel_id), None)
    if channel is None:
        raise SystemExit(f"Unknown channel '{channel_id}'")
    brief_dir = ROOT / "explainers" / brief_id
    if not (brief_dir / "brief.json").is_file():
        raise SystemExit(f"No brief 'explainers/{brief_id}'")
    brief = json.loads((brief_dir / "brief.json").read_text(encoding="utf-8"))
    caption = (caption or f"{brief['title']}\n\n{brief.get('description', '')}").strip()[:2200]
    token_name, user_name = tokens.instagram_secrets(channel)
    token, user_id = os.environ.get(token_name, "").strip(), os.environ.get(user_name, "").strip()
    if not token:
        raise SystemExit(f"No Instagram token saved for {channel['name']} (secret {token_name})")
    ledger = cloud_scheduler.load_ledger()
    gate = cloud_scheduler.run_policy_gate(brief_dir, ledger)
    if gate.get("status") not in ("PASS", "WARN"):
        raise SystemExit(f"Policy gate refused '{brief_id}': {gate.get('block')}")
    url = video_url(brief_id, ledger, channel_id)
    if approve:
        user_id = account_id(token, user_id)
    if approve and already_posted(token, user_id, caption):
        raise SystemExit(f"{channel['name']} already has a post with this caption; not posting twice.")
    res = instagram.publish_reel(user_id, token, url, caption, dry_run=not approve, approve_publish=approve,
                                 poll_interval=30, max_polls=20)
    return {"channel": channel_id, "brief": brief_id, "dry_run": res["dry_run"], "media_id": res.get("media_id")}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m factory.post")
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("video-url")
    v.add_argument("--brief", required=True)
    i = sub.add_parser("instagram")
    i.add_argument("--channel", required=True)
    i.add_argument("--brief", required=True)
    i.add_argument("--caption", default="")
    i.add_argument("--approve-publish", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "video-url":
        print(video_url(a.brief, cloud_scheduler.load_ledger()))
    else:
        print(json.dumps(post_instagram(a.channel, a.brief, a.caption, a.approve_publish)))


if __name__ == "__main__":
    main()
