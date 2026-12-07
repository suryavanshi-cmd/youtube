"""YouTube Data API v3 uploader (official API only, private by default).

Also usable directly, as before: `python upload.py --file ... --title ...`
(root `upload.py` is a thin wrapper around `main()` here).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from ..core.config import ROOT

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN = ROOT / "token.json"
SECRETS = ROOT / "client_secrets.json"


def _load_env():
    try:
        from dotenv import load_dotenv
    except ImportError:  # optional
        return
    load_dotenv(ROOT / ".env")


def get_credentials(bootstrap: bool = False, token_env: str = "YOUTUBE_TOKEN_JSON", allow_local_files: bool = True):
    _load_env()
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    raw = os.getenv(token_env)
    if raw and not bootstrap:
        creds = Credentials.from_authorized_user_info(json.loads(raw), SCOPES)
    elif not bootstrap and allow_local_files and TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    else:
        creds = None
    if creds and creds.refresh_token and not creds.valid:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if os.getenv("CI", "").lower() == "true":
            raise RuntimeError(f"Valid {token_env} with refresh token required in CI")
        if not allow_local_files:
            raise RuntimeError(f"Set {token_env} for this channel (see docs/SECRETS.md)")
        raw_client = os.getenv("YOUTUBE_CLIENT_SECRETS_JSON")
        flow = (InstalledAppFlow.from_client_config(json.loads(raw_client), SCOPES)
                if raw_client else InstalledAppFlow.from_client_secrets_file(str(SECRETS), SCOPES))
        creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not creds.refresh_token:
        raise RuntimeError("Missing refresh token; run python upload.py --authorize locally")
    if allow_local_files and (bootstrap or (not raw and os.getenv("CI", "").lower() != "true")):
        fd = os.open(str(TOKEN), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(creds.to_json())
        TOKEN.chmod(0o600)
    return creds


def build_status(privacy: str, made_for_kids: bool, publish_at: str | None, approve_publish: bool) -> dict:
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": made_for_kids}
    if publish_at:
        date = datetime.fromisoformat(publish_at.replace("Z", "+00:00"))
        if date.tzinfo is None or date <= datetime.now(timezone.utc):
            raise ValueError("Schedule must be a future timezone-aware timestamp")
        status.update(privacyStatus="private", publishAt=date.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"))
    if (privacy != "private" or publish_at) and not approve_publish:
        raise ValueError("Use --approve-publish to authorize nonprivate or scheduled publication")
    return status


def upload_video(path: Path, title: str, description: str, tags: list[str], category: str, status: dict, creds) -> str:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Video must be an existing nonempty file")
    if not 1 <= len(title) <= 100:
        raise ValueError("Title must contain 1–100 characters")
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)
    request = youtube.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title, "description": description, "tags": tags, "categoryId": category}, "status": status},
        media_body=MediaFileUpload(str(path), chunksize=8 * 1024 * 1024, resumable=True),
    )
    response = None
    while response is None:
        progress, response = request.next_chunk(num_retries=5)
        if progress:
            print(f"Uploading: {progress.progress():.0%}", flush=True)
    print("Upload accepted:", "https://www.youtube.com/watch?v=" + response["id"])
    print("Visibility:", response.get("status", {}).get("privacyStatus"))
    return response["id"]


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--authorize"]:
        if os.getenv("CI", "").lower() == "true":
            raise RuntimeError("Authorization requires a local browser")
        get_credentials(bootstrap=True)
        print("Authorization saved to token.json; no video uploaded.")
        return
    p = argparse.ArgumentParser(description="Upload an existing video to YouTube")
    p.add_argument("--file", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--tags", nargs="*", default=[])
    p.add_argument("--category", default="22")
    p.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    p.add_argument("--publish-at")
    p.add_argument("--approve-publish", action="store_true")
    audience = p.add_mutually_exclusive_group(required=True)
    audience.add_argument("--made-for-kids", action="store_true")
    audience.add_argument("--not-made-for-kids", dest="made_for_kids", action="store_false")
    a = p.parse_args(argv)
    status = build_status(a.privacy, a.made_for_kids, a.publish_at, a.approve_publish)
    upload_video(Path(a.file), a.title, a.description, a.tags, a.category, status, get_credentials())


if __name__ == "__main__":
    main()
