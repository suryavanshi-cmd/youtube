"""List and publish already-uploaded videos on the owner's channel.

upload.py only holds the `youtube.upload` permission, which cannot read the channel or change a
video's visibility. This tool keeps a separate sign-in with the `youtube` permission in
secrets/youtube/manage_token.json (never committed) and reuses client_secrets.json.

  python tools/youtube_publish.py authorize            # once: opens a browser to sign in
  python tools/youtube_publish.py list [--match TEXT]  # id, visibility, AI flag, title
  python tools/youtube_publish.py publish ID [ID ...] --owner-approved

`publish` sets visibility public, made-for-kids false and containsSyntheticMedia true
(our voices are AI). It refuses to run without --owner-approved: only use it when the owner
asked, in the current conversation, to publish those videos.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

BASE = Path(os.environ.get("YT_BASE", Path(__file__).resolve().parent.parent))
SECRETS = BASE / "client_secrets.json"
TOKEN = BASE / "secrets" / "youtube" / "manage_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube"]


def _save(creds: Credentials) -> None:
    TOKEN.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(TOKEN), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(creds.to_json())


def credentials(bootstrap: bool = False) -> Credentials:
    creds = None if bootstrap or not TOKEN.exists() else Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save(creds)
    if not creds or not creds.valid:
        if not bootstrap:
            raise SystemExit("Not signed in: run `python tools/youtube_publish.py authorize` first.")
        creds = InstalledAppFlow.from_client_secrets_file(str(SECRETS), SCOPES).run_local_server(port=0)
        _save(creds)
    return creds


def service():
    return build("youtube", "v3", credentials=credentials(), cache_discovery=False)


def list_videos(match: str | None) -> list[dict]:
    yt = service()
    ch = yt.channels().list(part="contentDetails,snippet", mine=True).execute()["items"][0]
    print("channel:", ch["snippet"]["title"])
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        token = r.get("nextPageToken")
        if not token:
            break
    out = []
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()["items"]:
            if match and match not in v["snippet"]["title"]:
                continue
            out.append(v)
            s = v["status"]
            print(v["id"], s["privacyStatus"], "AI" if s.get("containsSyntheticMedia") else "-",
                  v["snippet"]["publishedAt"][:10], v["snippet"]["title"])
    return out


def publish(ids: list[str]) -> None:
    yt = service()
    for v in yt.videos().list(part="status,snippet", id=",".join(ids)).execute()["items"]:
        st = v["status"]
        new = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable") if k in st}
        new.update(privacyStatus="public", selfDeclaredMadeForKids=False, containsSyntheticMedia=True)
        s = yt.videos().update(part="status", body={"id": v["id"], "status": new}).execute()["status"]
        print(v["id"], "->", s.get("privacyStatus"), "AI:", s.get("containsSyntheticMedia"), v["snippet"]["title"])


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("authorize")
    lp = sub.add_parser("list")
    lp.add_argument("--match")
    pp = sub.add_parser("publish")
    pp.add_argument("ids", nargs="+")
    pp.add_argument("--owner-approved", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "authorize":
        credentials(bootstrap=True)
        print("Signed in. Token saved to", TOKEN)
    elif a.cmd == "list":
        list_videos(a.match)
    else:
        if not a.owner_approved:
            raise SystemExit("Refusing: pass --owner-approved only when the owner asked to publish these videos.")
        publish(a.ids)


if __name__ == "__main__":
    main()
