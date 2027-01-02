"""Share kit (spec 007, AC-17..AC-18): ready-to-paste Marathi messages for WhatsApp groups, Instagram and college
groups, built from the brief. Nothing is posted anywhere: Gaurav copies them by hand.

    python -m growth sharekit explainers/<id> [--url https://youtu.be/...]

Writes explainers/<id>/share.md. The share-kit skill then rewrites the drafts in natural Marathi; this module only
fills facts from the brief (title, hook, what the viewer learns, link) so nothing is invented.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

URL_PLACEHOLDER = "{{VIDEO_URL}}"


def _clean(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"#\S+", "", t or "")).strip()


def _points(brief: dict, n: int = 3) -> list[str]:
    """On-screen headlines of the middle scenes: what the viewer will learn (already fact-checked text)."""
    scenes = (brief.get("scenes") or [])[1:-1]
    out = []
    for s in scenes:
        o = _clean(s.get("ost", ""))
        if o and o not in out and len(o) <= 40:
            out.append(o)
    step = max(1, len(out) // n) if out else 1
    return out[::step][:n]


def kit(brief: dict, url: str | None = None) -> dict:
    url = url or URL_PLACEHOLDER
    title = _clean(brief.get("title", ""))
    scenes = brief.get("scenes") or []
    hook = _clean(scenes[0].get("voiceover", "")) if scenes else title
    pts = _points(brief)
    bullets = "\n".join(f"• {p}" for p in pts)
    tags = [t if t.startswith("#") else "#" + t.replace(" ", "") for t in brief.get("tags", [])[:6]]
    tags = list(dict.fromkeys(["#मराठी", *tags]))[:8]
    whatsapp = f"*{title}*\n\n{hook}\n\n{bullets}\n\n▶️ {url}\n\nआवडला तर तुमच्या ग्रुपवर पाठवा 🙏"
    instagram = f"{hook}\n\n{bullets}\n\nपूर्ण व्हिडिओ: link in bio / YouTube वर \"{title}\"\n\n{' '.join(tags)}"
    college = (f"11वी-12वी / कॉलेजच्या मित्रांसाठी, सोप्या मराठीत: *{title}*\n\n{bullets}\n\n"
               f"Basic पासून, सोप्या भाषेत समजावलंय 👉 {url}")
    return {"title": title, "url": url, "whatsapp": whatsapp, "instagram": instagram, "college_group": college,
            "rules": ["Post once per group, no tagging people, no forwarding chains.",
                      "Only groups you are a member of; follow each group's rules.",
                      "Replace {{VIDEO_URL}} with the real link after the video is public."]}


def markdown(k: dict) -> str:
    return "\n".join([
        f"# Share kit — {k['title']}", "", "Drafts. Nothing here is posted automatically; copy and paste by hand.", "",
        "## WhatsApp groups", "", "```", k["whatsapp"], "```", "",
        "## Instagram caption (Reel / Story)", "", "```", k["instagram"], "```", "",
        "## College / class group", "", "```", k["college_group"], "```", "",
        "## Rules", "", *[f"- {r}" for r in k["rules"]], ""])


def write_dir(brief_dir: str | Path, url: str | None = None) -> dict:
    d = Path(brief_dir)
    k = kit(json.loads((d / "brief.json").read_text(encoding="utf-8")), url)
    (d / "share.md").write_text(markdown(k), encoding="utf-8")
    return {**k, "file": str(d / "share.md")}
