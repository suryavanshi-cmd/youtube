"""Instagram Reels Graph API container flow & pre-publish channel verification.

Safe by default:
- Never sends network publishing calls unless `publishing_enabled` and `channel.enabled`
  are true AND `approve_publish=True` is passed explicitly.
- Validates public HTTPS video_url (required by Meta's Graph API Reels container flow,
  e.g. a Cloudflare R2 presigned/public URL).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .brief import Brief
from .paths import ROOT, build_dir

GRAPH_API_BASE = "https://graph.facebook.com/v21.0"


def _graph_request(method: str, url: str, params: dict | None = None, token: str = "") -> dict:
    headers = {}
    data = None
    full_url = url
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if params:
        encoded = urllib.parse.urlencode(params)
        if method == "GET":
            full_url = f"{url}?{encoded}"
        else:
            data = encoded.encode("utf-8")
    req = urllib.request.Request(full_url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Instagram Graph API {e.code}: {e.read()[:400].decode('utf-8', 'replace')}") from e


def build_container_payload(video_url: str, caption: str, thumb_offset_ms: int = 1400, share_to_feed: bool = True) -> dict:
    """Validate and construct the Meta Graph API Reels container payload."""
    if not isinstance(video_url, str) or not video_url.startswith("https://"):
        raise ValueError("Instagram Reels Graph API requires a public https:// video_url (stage MP4 on Cloudflare R2/S3 first)")
    return {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption[:2200],
        "share_to_feed": "true" if share_to_feed else "false",
        "thumb_offset": str(max(0, int(thumb_offset_ms))),
    }


def publish_reel(
    ig_user_id: str,
    access_token: str,
    video_url: str,
    caption: str,
    *,
    dry_run: bool = True,
    approve_publish: bool = False,
    poll_interval: float = 3.0,
    max_polls: int = 20,
) -> dict:
    """Create, poll, and publish an Instagram Reel container (dry-run by default)."""
    payload = build_container_payload(video_url, caption)
    if dry_run or not approve_publish:
        return {"dry_run": True, "ig_user_id": ig_user_id, "payload": payload}
    if not ig_user_id or not access_token:
        raise RuntimeError("Missing IG user ID or access token")

    created = _graph_request("POST", f"{GRAPH_API_BASE}/{ig_user_id}/media", payload, access_token)
    creation_id = created.get("id")
    if not creation_id:
        raise RuntimeError(f"Container creation failed: {created}")

    status = "IN_PROGRESS"
    for _ in range(max_polls):
        info = _graph_request("GET", f"{GRAPH_API_BASE}/{creation_id}", {"fields": "status_code,status"}, access_token)
        status = info.get("status_code", "UNKNOWN")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram container {creation_id} failed: {info}")
        time.sleep(poll_interval)
    if status != "FINISHED":
        raise RuntimeError(f"Instagram container {creation_id} timed out at status={status}")

    published = _graph_request("POST", f"{GRAPH_API_BASE}/{ig_user_id}/media_publish", {"creation_id": creation_id}, access_token)
    return {"dry_run": False, "creation_id": creation_id, "media_id": published.get("id")}


def publish_preflight(brief: Brief, channels_cfg_path: Path | None = None) -> dict:
    """Offline safety & readiness report across YouTube + Instagram gates."""
    cfg_path = channels_cfg_path or (ROOT / "factory" / "channels.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    ch = next((c for c in cfg.get("channels", []) if c["id"] == brief.channel), None)
    prefix = ch["secret_prefix"] if ch else brief.channel.upper()
    qa_path = build_dir(brief.id) / "qa" / "report.json"
    qa_rep = json.loads(qa_path.read_text(encoding="utf-8")) if qa_path.exists() else {}
    fc_path = ROOT / "explainers" / brief.id / "factcheck.md"
    fc_pass = fc_path.is_file() and "PASS" in fc_path.read_text(encoding="utf-8").splitlines()[-1]

    yt_token_env = f"{prefix}_YOUTUBE_TOKEN_JSON"
    ig_token_env = f"{prefix}_IG_ACCESS_TOKEN"
    ig_user_env = f"{prefix}_IG_USER_ID"
    blockers: list[str] = []
    if not cfg.get("publishing_enabled"):
        blockers.append("global publishing_enabled is false in factory/channels.json")
    if not ch or not ch.get("enabled"):
        blockers.append(f"channel '{brief.channel}' is disabled in factory/channels.json")
    if not qa_rep.get("ok") or not qa_rep.get("publishable"):
        blockers.append("QA report missing, failed, or non-publishable (silent voice)")
    if brief.kind == "factual" and not fc_pass:
        blockers.append(f"factcheck.md missing PASS verdict ({fc_path.relative_to(ROOT)})")

    return {
        "id": brief.id,
        "channel": brief.channel,
        "platform_target": getattr(brief, "platform", "both"),
        "qa_publishable": bool(qa_rep.get("publishable")),
        "factcheck_pass": fc_pass,
        "youtube_token_configured": bool(os.environ.get(yt_token_env) or (brief.channel == "marathi_sense" and (ROOT / "token.json").is_file())),
        "instagram_token_configured": bool(os.environ.get(ig_token_env) and os.environ.get(ig_user_env)),
        "ready_to_publish": len(blockers) == 0,
        "blockers": blockers,
    }
