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

def get_credentials(bootstrap=False):
    raw = os.getenv("YOUTUBE_TOKEN_JSON")
    if raw and not bootstrap:
        info = json.loads(raw)
        creds = Credentials.from_authorized_user_info(info, SCOPES)
    elif not bootstrap and TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    else:
        creds = None
    if creds and creds.refresh_token and not creds.valid:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if os.getenv("CI", "").lower() == "true":
            raise RuntimeError("Valid YOUTUBE_TOKEN_JSON with refresh token required in CI")
        raw_client = os.getenv("YOUTUBE_CLIENT_SECRETS_JSON")
        flow = (InstalledAppFlow.from_client_config(json.loads(raw_client), SCOPES)
                if raw_client else InstalledAppFlow.from_client_secrets_file(str(SECRETS), SCOPES))
        creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not creds.refresh_token:
        raise RuntimeError("Missing refresh token; run python upload.py --authorize locally")
    if bootstrap or (not raw and os.getenv("CI", "").lower() != "true"):
        fd = os.open(str(TOKEN), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(creds.to_json())
        TOKEN.chmod(0o600)
    return creds

def authenticate():
    return build("youtube", "v3", credentials=get_credentials(), cache_discovery=False)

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
    if (args.privacy != "private" or args.publish_at) and not args.approve_publish:
        raise ValueError("Use --approve-publish to authorize nonprivate or scheduled publication")
    request = authenticate().videos().insert(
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
    if sys.argv[1:] == ["--authorize"]:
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
    p.add_argument("--privacy", choices=["private","unlisted","public"], default="private")
    p.add_argument("--publish-at")
    p.add_argument("--approve-publish", action="store_true")
    audience = p.add_mutually_exclusive_group(required=True)
    audience.add_argument("--made-for-kids", action="store_true")
    audience.add_argument("--not-made-for-kids", dest="made_for_kids", action="store_false")
    upload(p.parse_args())

if __name__ == "__main__":
    main()
