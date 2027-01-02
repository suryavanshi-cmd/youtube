"""Search-ready YouTube metadata (title, full description, hashtags, tags) built from a video's brief.json.

Deterministic, no network. Used by tools/youtube_publish.py when the owner asks to publish uploaded videos.

YouTube rules this follows (support.google.com/youtube/answer/6390658, checked 2026-12-17):
- more than 60 hashtags makes YouTube ignore all of them, and unrelated or excessive hashtags count as
  misleading metadata, so we keep a short, relevant set (MAX_HASHTAGS);
- the first 3 hashtags of the description show above the title, so the channel/language ones come first;
- tags may total 500 characters (a tag with a space counts 2 more for its quotes);
- chapters need 0:00 first, at least 3 of them, each at least 10 s long.
"""
from __future__ import annotations

import re

MAX_HASHTAGS = 8
MAX_TAG_CHARS = 500
MAX_TITLE = 100
MAX_DESCRIPTION = 5000

LEAD_HASHTAGS = ["#मराठी", "#Marathi", "#MarathiSense"]
SERIES_HASHTAG = "#शून्यतेAI"
CHANNEL_TAGS = ["Marathi Sense", "मराठी", "Marathi", "सोप्या मराठीत", "AI in Marathi", "technology in Marathi",
                "Marathi tech", "मराठी माहिती"]
CTA = ("👉 पुढचा भाग चुकवायचा नसेल तर Subscribe करा 🔔, आवडलं तर Like करा, "
       "आणि ज्याला हे समजायला हवं त्या मित्राला Share करा!")
AI_NOTE = "ℹ️ या व्हिडिओतला आवाज AI (text-to-speech) आहे आणि सगळी चित्रं code ने बनवली आहेत."
PLACEHOLDER = re.compile(r"^\s*Chapters:.*after render.*$", re.MULTILINE)
HASHTAG = re.compile(r"(?<!\S)#(?!\d+(?!\w))[^\s#]+")  # "#1" is numbering, not a hashtag


def is_short(brief: dict) -> bool:
    return "#shorts" in str(brief.get("title", "")).lower() or total_seconds(brief) <= 180


def total_seconds(brief: dict) -> float:
    return sum(float(s.get("seconds") or 0) for s in brief.get("scenes", []))


def in_series(brief: dict) -> bool:
    text = f"{brief.get('id', '')} {brief.get('title', '')}"
    return "zero-to-ai" in text or "शून्य ते AI" in text


def _ts(sec: float) -> str:
    s = int(sec)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def chapters(brief: dict, max_chapters: int = 12, min_len: float = 10.0) -> list[str]:
    """Chapter lines from scene `ost` headlines, merged so each lasts >= min_len s. [] when YouTube would reject them."""
    starts, t = [], 0.0
    for s in brief.get("scenes", []):
        label = str(s.get("ost") or "").strip()
        if label:
            starts.append((t, label))
        t += float(s.get("seconds") or 0)
    if not starts:
        return []
    starts[0] = (0.0, starts[0][1])
    total = t
    target = max(min_len, total / max_chapters)
    picked = [starts[0]]
    for st, label in starts[1:]:
        if st - picked[-1][0] >= target and total - st >= min_len:
            picked.append((st, label))
    if len(picked) < 3:
        return []
    return [f"{_ts(st)} {label}" for st, label in picked]


def key_points(brief: dict, limit: int = 6) -> list[str]:
    seen, out = set(), []
    for s in brief.get("scenes", [])[1:]:
        label = str(s.get("ost") or "").strip(" ✔")
        if label and label not in seen and not label.startswith("भाग") and len(out) < limit:
            seen.add(label)
            out.append(label)
    return out


def _hashtag(word: str) -> str:
    return "#" + re.sub(r"[^\w\u0900-\u097F]", "", word.replace(" ", ""))


def hashtags(brief: dict, existing: list[str]) -> list[str]:
    tags = list(LEAD_HASHTAGS)
    if in_series(brief):
        tags.append(SERIES_HASHTAG)
    for h in existing:
        if h not in tags and h.lower() not in {"#shorts"}:
            tags.append(h)
    for t in brief.get("tags", []):
        if len(tags) >= MAX_HASHTAGS - 1:
            break
        h = _hashtag(str(t))
        if len(h) > 2 and h.lower() not in {x.lower() for x in tags} and h.lower() != "#shorts":
            tags.append(h)
    tags = tags[:MAX_HASHTAGS - 1 if is_short(brief) else MAX_HASHTAGS]
    if is_short(brief):
        tags.append("#Shorts")
    return tags


def description(brief: dict) -> str:
    raw = PLACEHOLDER.sub("", str(brief.get("description", "")))
    existing = HASHTAG.findall(raw)
    body = HASHTAG.sub("", raw)
    body = re.sub(r"[ \t]+\n", "\n", body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()

    parts = [body]
    ch = [] if is_short(brief) else chapters(brief)
    if ch:
        parts.append("⏱️ Chapters\n" + "\n".join(ch))
    else:
        kp = key_points(brief)
        if kp:
            parts.append("📌 या व्हिडिओत:\n" + "\n".join(f"• {k}" for k in kp))
    if in_series(brief):
        parts.append("📚 मालिका: शून्य ते AI — ० आणि १ पासून AI पर्यंत, सोप्या मराठीत. "
                     "सगळे भाग क्रमाने: प्लेलिस्ट \"शून्य ते AI — सगळे भाग\".")
    parts.append(CTA)
    parts.append(AI_NOTE)  # always: the gate's patterns also match unrelated lines like "CD चा आवाज आणि AI weights"
    sources = [s for s in brief.get("sources", []) if str(s).startswith("https://")]
    if sources:
        parts.append("🔗 स्रोत (Sources):\n" + "\n".join(sources))
    parts.append(" ".join(hashtags(brief, existing)))
    text = "\n\n".join(p for p in parts if p)
    text = text.replace("<", "‹").replace(">", "›")  # YouTube rejects angle brackets in descriptions
    if len(text) > MAX_DESCRIPTION:  # drop sources first, keep hashtags last
        tail = parts[-1]
        text = text[:MAX_DESCRIPTION - len(tail) - 3].rsplit("\n", 1)[0] + "\n\n" + tail
    return text


def _tag_cost(t: str) -> int:
    return len(t) + (2 if " " in t else 0) + 1


def tags(brief: dict) -> list[str]:
    out, used, seen = [], 0, set()
    base = [str(t) for t in brief.get("tags", [])]
    series = ["शून्य ते AI", "Zero to AI Marathi"] if in_series(brief) else []
    for t in base + series + CHANNEL_TAGS:
        t = t.strip().replace("<", "").replace(">", "")
        if not t or t.lower() in seen or t.lower() == "shorts":
            continue
        if used + _tag_cost(t) > MAX_TAG_CHARS:
            continue
        out.append(t)
        seen.add(t.lower())
        used += _tag_cost(t)
    return out


def title(brief: dict) -> str:
    t = str(brief.get("title", "")).replace("<", "").replace(">", "").strip()
    return t if len(t) <= MAX_TITLE else t[:MAX_TITLE].rsplit(" ", 1)[0]


def metadata(brief: dict) -> dict:
    """snippet fields for videos.update: Education category, Marathi language."""
    return {"title": title(brief), "description": description(brief), "tags": tags(brief),
            "categoryId": "27", "defaultLanguage": "mr", "defaultAudioLanguage": "mr"}
