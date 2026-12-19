"""First-hour comment helper (spec 007, AC-14..AC-16): fetch a video's comments read-only, sort the ones that deserve a
reply first, and leave a file for the comment-replies skill to draft answers into. NOTHING is posted: replies are
drafts for Gaurav to paste in YouTube Studio (posting needs his explicit approval and a separate change).

    python -m growth comments <youtube_id> --channel marathi_sense      # on the Mac (dashboard OAuth)

Writes growth/data/comments/<youtube_id>.json: {"video_id", "as_of", "to_reply": [...], "skipped": [...]}.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from . import ledger

QUESTION = re.compile(r"\?|\b(how|why|what|which|when|can|does|is it)\b|कसं|कसे|कशी|(?<!\S)का(?!\S)|काय|कधी|कोणत|किती|कुठ|शक्य|"
                      r"सांगा|समजलं नाही|समजले नाही|doubt|डाउट", re.I)
SPAM = re.compile(r"https?://|www\.|whatsapp\s*\+?\d|telegram|t\.me/|sub(scribe)?\s*(to|for)\s*sub|check my channel|"
                  r"माझ्या चॅनेल|earn \S+ (daily|per day)|crypto (signal|profit)", re.I)
HATE_HINT = re.compile(r"\b(idiot|stupid|fake|chutiya|bc|mc)\b|फालतू|बकवास", re.I)


def kind(text: str) -> str:
    if SPAM.search(text):
        return "spam"
    if HATE_HINT.search(text):
        return "negative"
    if QUESTION.search(text):
        return "question"
    if len(text.strip()) <= 3:
        return "emoji"
    return "comment"


def triage(comments: list[dict], owner_channel_id: str | None = None, limit: int = 30) -> dict:
    """comments: [{id, author, author_channel_id, text, likes, replies, owner_replied, published}].
    Order: unanswered questions, then negative (answer calmly or leave), then other comments; by likes, then oldest.
    Spam is skipped (hide it in Studio). Comments the owner already answered are skipped."""
    rank = {"question": 0, "negative": 1, "comment": 2, "emoji": 3}
    keep, skipped = [], []
    for c in comments:
        k = kind(c.get("text", ""))
        own = owner_channel_id and c.get("author_channel_id") == owner_channel_id
        if k == "spam" or own or c.get("owner_replied"):
            skipped.append({**c, "kind": k, "why": "spam" if k == "spam" else "already answered / ours"})
            continue
        keep.append({**c, "kind": k})
    keep.sort(key=lambda c: (rank[c["kind"]], -int(c.get("likes") or 0), c.get("published", "")))
    return {"to_reply": keep[:limit], "skipped": skipped, "more": max(0, len(keep) - limit)}


def fetch(channel: str, video_id: str, limit: int = 300) -> tuple[list[dict], str | None]:
    """Read-only YouTube Data API call (commentThreads.list). Mac only: needs the dashboard OAuth token."""
    from dashboard import youtube as yt_mod  # Mac only

    yt = yt_mod._yt(channel)
    me = yt.channels().list(part="id", mine=True).execute().get("items", [{}])[0].get("id")
    out, token = [], None
    while len(out) < limit:
        r = yt.commentThreads().list(part="snippet,replies", videoId=video_id, maxResults=100, pageToken=token,
                                     textFormat="plainText", order="time").execute()
        for it in r.get("items", []):
            top = it["snippet"]["topLevelComment"]
            s = top["snippet"]
            replies = (it.get("replies") or {}).get("comments", [])
            out.append({"id": top["id"], "author": s.get("authorDisplayName"),
                        "author_channel_id": (s.get("authorChannelId") or {}).get("value"),
                        "text": s.get("textDisplay", ""), "likes": s.get("likeCount", 0),
                        "replies": it["snippet"].get("totalReplyCount", 0), "published": s.get("publishedAt", ""),
                        "owner_replied": any((x["snippet"].get("authorChannelId") or {}).get("value") == me
                                             for x in replies)})
        token = r.get("nextPageToken")
        if not token:
            break
    return out, me


def run(channel: str, video_id: str, data_dir: Path | None = None) -> dict:
    comments, me = fetch(channel, video_id)
    res = {"video_id": video_id, "channel": channel, "as_of": datetime.now(timezone.utc).isoformat(timespec="minutes"),
           "total": len(comments), **triage(comments, me)}
    d = Path(data_dir or ledger.DATA) / "comments"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{video_id}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res
