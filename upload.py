import argparse
import os
import json
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN = BASE / "token.json"
SECRETS = BASE / "client_secrets.json"
SECRETS_DIR = BASE / "secrets" / "youtube"


def _paths_for_channel(channel: str | None) -> tuple[Path, Path]:
    if not channel:
        return TOKEN, SECRETS
    tok = SECRETS_DIR / f"{channel}.json"
    sec = SECRETS_DIR / f"{channel}_client_secrets.json"
    return tok, (sec if sec.exists() else SECRETS)


def get_credentials(bootstrap=False, channel=None):
    token_file, secrets_file = _paths_for_channel(channel)
    env_prefix = f"{channel.upper()}_" if channel else ""
    raw = os.getenv(f"{env_prefix}YOUTUBE_TOKEN_JSON") or (None if channel else os.getenv("YOUTUBE_TOKEN_JSON"))
    if raw and not bootstrap:
        info = json.loads(raw)
        creds = Credentials.from_authorized_user_info(info)
    elif not bootstrap and token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file))
    else:
        creds = None
    if creds and creds.refresh_token and not creds.valid:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if os.getenv("CI", "").lower() == "true":
            raise RuntimeError("Valid YOUTUBE_TOKEN_JSON with refresh token required in CI")
        raw_client = os.getenv(f"{env_prefix}YOUTUBE_CLIENT_SECRETS_JSON") or (None if channel else os.getenv("YOUTUBE_CLIENT_SECRETS_JSON"))
        flow = (InstalledAppFlow.from_client_config(json.loads(raw_client), SCOPES)
                if raw_client else InstalledAppFlow.from_client_secrets_file(str(secrets_file), SCOPES))
        creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not creds.refresh_token:
        raise RuntimeError("Missing refresh token; run python upload.py --authorize locally")
    if bootstrap or (not raw and os.getenv("CI", "").lower() != "true"):
        token_file.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(token_file), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(creds.to_json())
        token_file.chmod(0o600)
    return creds

def authenticate(channel=None):
    return build("youtube", "v3", credentials=get_credentials(channel=channel), cache_discovery=False)

def upload(args):
    path = Path(args.file)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Video must be an existing nonempty file")
    if not 1 <= len(args.title) <= 100:
        raise ValueError("Title must contain 1–100 characters")
    status = {"privacyStatus": args.privacy, "selfDeclaredMadeForKids": args.made_for_kids}
    if args.publish_at:
        date = datetime.fromisoformat(args.publish_at.replace("Z", "+00:00"))
        if date.tzinfo is None or date <= datetime.now(timezone.utc):
            raise ValueError("Schedule must be a future timezone-aware timestamp")
        status.update(privacyStatus="private", publishAt=date.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"))
    if getattr(args, "synthetic_media", False):
        status["containsSyntheticMedia"] = True  # YouTube altered/synthetic content disclosure
    if (args.privacy != "private" or args.publish_at) and not args.approve_publish:
        raise ValueError("Use --approve-publish to authorize nonprivate or scheduled publication")
    request = authenticate(channel=getattr(args, "channel", None)).videos().insert(
        part="snippet,status",
        body={"snippet": {"title": args.title, "description": args.description, "tags": args.tags, "categoryId": args.category}, "status": status},
        media_body=MediaFileUpload(str(path), chunksize=8*1024*1024, resumable=True),
    )
    response = None
    while response is None:
        progress, response = request.next_chunk(num_retries=5)
        if progress:
            print(f"Uploading: {progress.progress():.0%}", flush=True)
    print("Upload accepted:", "https://www.youtube.com/watch?v=" + response["id"])
    print("Visibility:", response.get("status", {}).get("privacyStatus"))
    return response["id"]

def main():
    import sys
    if "--authorize" in sys.argv[1:]:
        ap = argparse.ArgumentParser(description="Authorize a YouTube OAuth channel locally")
        ap.add_argument("--authorize", action="store_true")
        ap.add_argument("--channel", default=None)
        aa = ap.parse_args()
        if os.getenv("CI", "").lower() == "true":
            raise RuntimeError("Authorization requires a local browser")
        get_credentials(bootstrap=True, channel=aa.channel)
        tok, _ = _paths_for_channel(aa.channel)
        print(f"Authorization saved to {tok.relative_to(BASE)}; no video uploaded.")
        return
    p = argparse.ArgumentParser(description="Upload an existing video to YouTube")
    p.add_argument("--channel", default=None, help="Optional channel id for per-channel OAuth in secrets/youtube/")
    p.add_argument("--file", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--tags", nargs="*", default=[])
    p.add_argument("--category", default="22")
    p.add_argument("--privacy", choices=["private","unlisted","public"], default="private")
    p.add_argument("--publish-at")
    p.add_argument("--approve-publish", action="store_true")
    p.add_argument("--synthetic-media", action="store_true", help="declare altered/synthetic content (AI voice/visuals)")
    audience = p.add_mutually_exclusive_group(required=True)
    audience.add_argument("--made-for-kids", action="store_true")
    audience.add_argument("--not-made-for-kids", dest="made_for_kids", action="store_false")
    upload(p.parse_args())

if __name__ == "__main__":
    main()
