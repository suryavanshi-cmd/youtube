"""Search phrases people really type, from YouTube's own search suggestions (no login, no API quota).

Idea credit: `keywords` in github.com/chaitanya7517/yt-agents (ytagents/growth.py). No licence there, so this is our own
implementation, with Marathi + English question words for an Indian student audience.

    python -m growth keywords --seed "neural network" --seed "AI म्हणजे काय"

Each seed is expanded with question words; a phrase that comes back for many queries and near the top scores higher
(score += 10 - rank). Writes growth/data/keywords.json and keywords.md. Use the exact winning phrase in the title's first
40 characters, the first caption line and the description. Runs on the Mac (suggestqueries.google.com).
"""
from __future__ import annotations

import collections
import json
import time
from datetime import date
from pathlib import Path
from typing import Callable

from . import ledger

SUGGEST = "https://suggestqueries.google.com/complete/search"
AFTER = ["", "म्हणजे काय", "कसे काम करते", "मराठी", "marathi", "in marathi", "explained", "kaise kaam karta hai",
         "for students", "kya hai", "how it works", "क्या है"]
BEFORE = ["what is", "how", "why"]


def queries(seeds: list[str]) -> list[str]:
    out = []
    for s in seeds:
        out += [f"{s} {a}".strip() for a in AFTER] + [f"{b} {s}" for b in BEFORE]
    return list(dict.fromkeys(out))


def suggest(q: str, hl: str = "mr") -> list[str]:
    import urllib.parse
    import urllib.request

    url = SUGGEST + "?" + urllib.parse.urlencode({"client": "firefox", "ds": "yt", "hl": hl, "q": q})
    req = urllib.request.Request(url, headers={"User-Agent": "growth-keywords/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return list(json.loads(r.read().decode("utf-8", "replace"))[1])
    except Exception:
        return []


def rank(seeds: list[str], fetch: Callable[[str], list[str]], pause: float = 0.25) -> list[dict]:
    score: collections.Counter = collections.Counter()
    seen_for: dict[str, set] = collections.defaultdict(set)
    for q in queries(seeds):
        for i, phrase in enumerate(fetch(q)[:10]):
            score[phrase] += 10 - i
            seen_for[phrase].add(q)
        if pause:
            time.sleep(pause)
    return [{"phrase": p, "score": s, "queries": len(seen_for[p])} for p, s in score.most_common(120)]


def run(seeds: list[str], hl: str = "mr", data_dir: Path | None = None,
        fetch: Callable[[str], list[str]] | None = None) -> list[dict]:
    rows = rank(seeds, fetch or (lambda q: suggest(q, hl)), pause=0 if fetch else 0.25)
    d = Path(data_dir or ledger.DATA)
    d.mkdir(parents=True, exist_ok=True)
    (d / "keywords.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Search phrases ({date.today()})", "", f"Seeds: {', '.join(seeds)}", "",
          "From YouTube search suggestions. Higher score = suggested more often and nearer the top.", "",
          "| # | phrase | score | seen in |", "|---|---|---|---|"]
    md += [f"| {i} | {r['phrase']} | {r['score']} | {r['queries']} |" for i, r in enumerate(rows[:80], 1)]
    (d / "keywords.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return rows
