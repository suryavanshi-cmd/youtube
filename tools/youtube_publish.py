"""List and publish already-uploaded videos on the owner's channel.

upload.py only holds the `youtube.upload` permission, which cannot read the channel or change a
video's visibility. This tool keeps a separate sign-in with the `youtube` permission in
secrets/youtube/manage_token.json (never committed) and reuses client_secrets.json.

  python tools/youtube_publish.py authorize            # once: opens a browser to sign in
  python tools/youtube_publish.py list [--match TEXT]  # id, visibility, AI flag, title
  python tools/youtube_publish.py publish ID [ID ...] --owner-approved
  python tools/youtube_publish.py plan [--out videos/publish-plan.json]   # match channel videos to briefs + gate
  python tools/youtube_publish.py make-private ID [ID ...] --owner-approved   # e.g. a duplicate upload
  python tools/youtube_publish.py publish-seo --plan videos/publish-plan.json [--dry-run] [--owner-approved]

`publish-seo` also rewrites title, full Marathi description (chapters or key points, series line, CTA,
AI-voice note, sources, a short set of relevant hashtags) and tags from each video's brief (growth/seo.py),
and skips any video whose policy gate BLOCKs or that repeats a brief already published.

`publish` sets visibility public, made-for-kids false and containsSyntheticMedia true
(our voices are AI). It refuses to run without --owner-approved: only use it when the owner
asked, in the current conversation, to publish those videos.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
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


def make_private(ids: list[str]) -> None:
    yt = service()
    for v in yt.videos().list(part="status,snippet", id=",".join(ids)).execute()["items"]:
        st = v["status"]
        new = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                  "containsSyntheticMedia") if k in st}
        new["privacyStatus"] = "private"
        s = yt.videos().update(part="status", body={"id": v["id"], "status": new}).execute()["status"]
        print(v["id"], "->", s.get("privacyStatus"), v["snippet"]["title"])


def _norm(t: str) -> str:
    return " ".join(str(t).replace("#Shorts", "").replace("#shorts", "").split()).strip(" |—-")


def match_briefs(videos: list[dict], briefs: dict[str, dict]) -> list[dict]:
    """Pair channel videos with briefs by title. Newest video wins when several share one brief (the rest: duplicate)."""
    by_title = {_norm(b.get("title", "")): bid for bid, b in briefs.items()}
    rows, taken = [], set()
    for v in sorted(videos, key=lambda v: v["snippet"]["publishedAt"], reverse=True):
        t = _norm(v["snippet"]["title"])
        bid = by_title.get(t) or next((b for k, b in by_title.items() if k and (k in t or t in k)), None)
        row = {"video_id": v["id"], "title": v["snippet"]["title"], "privacy": v["status"]["privacyStatus"],
               "brief": bid, "action": "publish"}
        if v["status"]["privacyStatus"] == "public":
            row["action"] = "already public: metadata only"
        if not bid:
            row["action"] = "skip: no matching brief"
        elif bid in taken:
            row["action"] = "skip: duplicate of a newer upload of the same brief"
        if bid:
            taken.add(bid)
        rows.append(row)
    return rows


def _gate(bid: str) -> tuple[str, list[str]]:
    sys.path.insert(0, str(BASE))
    from growth import policy
    r = policy.gate_brief_dir(BASE / "explainers" / bid, root=BASE)
    return r.status, r.blocks


def _load_briefs() -> dict[str, dict]:
    out = {}
    for p in sorted((BASE / "explainers").glob("*/brief.json")):
        try:
            out[p.parent.name] = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
    return out


def make_plan(out: Path) -> list[dict]:
    rows = match_briefs(list_videos(None), _load_briefs())
    for r in rows:
        if r["brief"] and not r["action"].startswith("skip"):
            status, blocks = _gate(r["brief"])
            r["gate"] = status
            if status == "BLOCK":
                r["action"] = "skip: gate BLOCK: " + "; ".join(blocks)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in rows:
        print(r["video_id"], r["privacy"], r.get("gate", "-"), r["brief"], "->", r["action"])
    print("plan written to", out)
    return rows


def publish_seo(plan: Path, dry_run: bool) -> None:
    sys.path.insert(0, str(BASE))
    from growth import seo
    briefs = _load_briefs()
    rows = [r for r in json.loads(plan.read_text(encoding="utf-8")) if not r["action"].startswith("skip")]
    yt = None if dry_run else service()
    for r in rows:
        if r.get("meta"):  # hand-written metadata for a video with no brief: text only, never a visibility change
            meta = dict(r["meta"])
        else:
            status, blocks = _gate(r["brief"])  # re-check: briefs may have changed since the plan
            if status == "BLOCK":
                print(r["video_id"], "SKIPPED, gate BLOCK:", "; ".join(blocks))
                continue
            meta = seo.metadata(briefs[r["brief"]])
        if dry_run:
            print(f"=== {r['video_id']} ({r.get('brief')}) -> public\n{meta.get('title', '(keeps current title)')}\n\n{meta['description']}\n\ntags: {meta['tags']}\n")
            continue
        v = yt.videos().list(part="status,snippet", id=r["video_id"]).execute()["items"][0]
        meta.setdefault("title", v["snippet"]["title"])
        meta.setdefault("categoryId", "27")
        meta.setdefault("defaultLanguage", "mr")
        meta.setdefault("defaultAudioLanguage", "mr")
        snippet = {k: meta[k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage",
                                        "defaultAudioLanguage")}
        st = v["status"]
        if r.get("meta") and st["privacyStatus"] != "public":
            print(r["video_id"], "SKIPPED: hand-written metadata is only applied to videos that are already public")
            continue
        new = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable") if k in st}
        new.update(privacyStatus="public", selfDeclaredMadeForKids=False, containsSyntheticMedia=True)
        res = yt.videos().update(part="snippet,status", body={"id": r["video_id"], "snippet": snippet,
                                                               "status": new}).execute()
        print(r["video_id"], "->", res["status"].get("privacyStatus"), "AI:", res["status"].get("containsSyntheticMedia"),
              res["snippet"]["title"])


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("authorize")
    lp = sub.add_parser("list")
    lp.add_argument("--match")
    pp = sub.add_parser("publish")
    pp.add_argument("ids", nargs="+")
    pp.add_argument("--owner-approved", action="store_true")
    mp = sub.add_parser("make-private")
    mp.add_argument("ids", nargs="+")
    mp.add_argument("--owner-approved", action="store_true")
    pl = sub.add_parser("plan")
    pl.add_argument("--out", default=str(BASE / "videos" / "publish-plan.json"))
    ps = sub.add_parser("publish-seo")
    ps.add_argument("--plan", default=str(BASE / "videos" / "publish-plan.json"))
    ps.add_argument("--dry-run", action="store_true")
    ps.add_argument("--owner-approved", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "authorize":
        credentials(bootstrap=True)
        print("Signed in. Token saved to", TOKEN)
    elif a.cmd == "list":
        list_videos(a.match)
    elif a.cmd == "make-private":
        if not a.owner_approved:
            raise SystemExit("Refusing: pass --owner-approved only when the owner asked to change these videos.")
        make_private(a.ids)
    elif a.cmd == "plan":
        make_plan(Path(a.out))
    elif a.cmd == "publish-seo":
        if not a.dry_run and not a.owner_approved:
            raise SystemExit("Refusing: pass --owner-approved only when the owner asked to publish these videos.")
        publish_seo(Path(a.plan), a.dry_run)
    else:
        if not a.owner_approved:
            raise SystemExit("Refusing: pass --owner-approved only when the owner asked to publish these videos.")
        publish(a.ids)


if __name__ == "__main__":
    main()
