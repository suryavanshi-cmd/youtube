"""Audience picks the next part: count "1" / "2" votes in a video's comments for its end-of-video poll.

Idea credit: the series tracker + next-episode poll in github.com/chaitanya7517/yt-agents (ytagents/series.py). No
licence there; this is our own code. We only READ comments. Posting or pinning the poll comment stays manual in Studio.

    python -m growth poll <youtube_video_id> --channel marathi_sense --option "CNN" --option "RNN"

One vote per commenter (their latest comment wins). A vote is a comment that is just the number, or that names one
option and not the other. Writes the tally into growth/data/polls.jsonl; the growth-strategist uses the winner as the
next part's topic (raise its `fit` in topics.json).
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from . import ledger

DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def vote_of(text: str, options: list[str]) -> int | None:
    t = text.translate(DIGITS).strip().lower()
    m = re.fullmatch(r"[^\w]*(?:option\s*)?(\d)[^\w]*", t)
    if m:
        n = int(m.group(1))
        return n if 1 <= n <= len(options) else None
    hits = [i for i, o in enumerate(options, 1) if o.strip() and o.strip().lower() in t]
    return hits[0] if len(hits) == 1 else None


def count(comments: list[dict], options: list[str]) -> dict:
    """comments: [{author, text, published}] -> {"options", "votes", "winner", "voters"}."""
    latest: dict[str, tuple[str, int]] = {}
    for c in comments:
        v = vote_of(c.get("text", ""), options)
        if v is None:
            continue
        who, when = c.get("author") or c.get("text"), c.get("published", "")
        if who not in latest or when >= latest[who][0]:
            latest[who] = (when, v)
    votes = [0] * len(options)
    for _, v in latest.values():
        votes[v - 1] += 1
    winner = None
    if votes and max(votes) > 0 and votes.count(max(votes)) == 1:
        winner = options[votes.index(max(votes))]
    return {"options": options, "votes": votes, "winner": winner, "voters": len(latest)}


def fetch_comments(channel: str, video_id: str, limit: int = 500) -> list[dict]:
    from dashboard import youtube as yt_mod  # Mac only

    yt, out, token = yt_mod._yt(channel), [], None
    while len(out) < limit:
        r = yt.commentThreads().list(part="snippet", videoId=video_id, maxResults=100, pageToken=token,
                                     textFormat="plainText").execute()
        for it in r.get("items", []):
            s = it["snippet"]["topLevelComment"]["snippet"]
            out.append({"author": s.get("authorChannelId", {}).get("value") or s.get("authorDisplayName"),
                        "text": s.get("textDisplay", ""), "published": s.get("publishedAt", "")})
        token = r.get("nextPageToken")
        if not token:
            break
    return out


def run(channel: str, video_id: str, options: list[str], data_dir: Path | None = None) -> dict:
    res = {"video_id": video_id, "as_of": date.today().isoformat(), **count(fetch_comments(channel, video_id), options)}
    d = Path(data_dir or ledger.DATA)
    d.mkdir(parents=True, exist_ok=True)
    with (d / "polls.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(res, ensure_ascii=False) + "\n")
    return res
