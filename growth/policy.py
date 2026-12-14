"""Pre-publish policy gate: monetisation (inauthentic / repetitive content), AI disclosure, copyright,
advertiser suitability, made-for-kids, sources and fact-check. Result: PASS | WARN | BLOCK.

The gate never uploads or changes anything. Private drafts are not gated; going public / unlisted / scheduled is.

Policy references (checked 2026-12-14; re-check when YouTube updates them):
- Inauthentic content (YPP): https://support.google.com/youtube/answer/1311392
- Altered or synthetic content disclosure: https://support.google.com/youtube/answer/14328491
- Advertiser-friendly guidelines: https://support.google.com/youtube/answer/6162278
- Made for kids (COPPA): https://support.google.com/youtube/answer/9528076

Optional sidecar `explainers/<id>/publish.json` declares what the brief cannot show:
  {"realistic_presenter": false, "lip_sync": false, "realistic_generated_footage": false,
   "contains_synthetic_media": true, "music_licence": "", "third_party_assets": [{"what": "", "licence": ""}],
   "variant_of": "<id of the video this is a declared Short/long cut of>"}
"""
from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

SIMILARITY_BLOCK = 0.80
DEFAULT_MAX_PUBLIC_PER_DAY = 2

# Advertiser-unfriendly vocabulary (EN + Marathi). "block" terms are never monetisable / unsafe for this channel.
AD_BLOCK_TERMS = [
    "porn", "nude", "nudity", "rape", "sex video", "बलात्कार", "अश्लील", "नग्न",
]
AD_WARN_TERMS = [
    "fuck", "shit", "bitch", "kill", "murder", "blood", "gore", "suicide", "bomb", "terror", "terrorist", "drugs",
    "cocaine", "weed", "gun", "shooting", "war", "hack into", "scam", "betting", "gambling", "casino",
    "आत्महत्या", "खून", "हत्या", "रक्त", "बॉम्ब", "दहशतवाद", "ड्रग्ज", "दारू", "जुगार", "सट्टा", "शिवी", "युद्ध",
]
SENSITIVE_TOPIC_TERMS = [  # AI personas may not front these topics (inauthentic-content update, July 2026)
    "invest", "stock market", "share market", "mutual fund", "loan", "tax", "insurance", "crypto", "trading",
    "medicine", "disease", "diagnosis", "treatment", "diet", "doctor", "legal", "lawyer", "court", "law",
    "गुंतवणूक", "शेअर बाजार", "म्युच्युअल फंड", "कर्ज", "आयकर", "विमा", "औषध", "आजार", "उपचार", "डॉक्टर",
    "कायदा", "न्यायालय", "वकील",
]
AI_NOTE_PATTERNS = [r"\bAI\b.*(voice|आवाज|narrat|निवेदन)", r"(voice|आवाज).*\bAI\b", r"AI[- ]generated", r"कृत्रिम आवाज",
                    r"synthetic", r"Text-to-Speech", r"TTS"]


@dataclass
class GateResult:
    video: str
    blocks: list[str] = field(default_factory=list)
    warns: list[str] = field(default_factory=list)
    passes: list[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        return "BLOCK" if self.blocks else ("WARN" if self.warns else "PASS")

    def to_dict(self) -> dict:
        return {"video": self.video, "status": self.status, "block": self.blocks, "warn": self.warns, "pass": self.passes}


def _text(brief: dict) -> str:
    parts = [brief.get("title", ""), brief.get("description", ""), " ".join(brief.get("tags", []))]
    for s in brief.get("scenes", []):
        parts += [s.get("ost", ""), s.get("voiceover", "")]
    return "\n".join(parts)


def _vo(brief: dict) -> str:
    return " ".join(s.get("voiceover", "") for s in brief.get("scenes", []))


def _grams(text: str, n: int = 4) -> set[str]:
    t = re.sub(r"\s+", " ", text.lower()).strip()
    return {t[i:i + n] for i in range(max(0, len(t) - n + 1))}


def similarity(a: dict, b: dict) -> float:
    """0..1: 0.6 x voiceover character-4-gram Jaccard + 0.4 x scene-template sequence ratio."""
    ga, gb = _grams(_vo(a)), _grams(_vo(b))
    text = len(ga & gb) / len(ga | gb) if ga and gb else 0.0
    ta = [s.get("template", "") for s in a.get("scenes", [])]
    tb = [s.get("template", "") for s in b.get("scenes", [])]
    tmpl = difflib.SequenceMatcher(None, ta, tb).ratio() if ta and tb else 0.0
    return round(0.6 * text + 0.4 * tmpl, 3)


def factcheck_passed(text: str | None) -> bool:
    if not text:
        return False
    if re.search(r"VERDICT\W{0,6}\s*\**\s*PASS", text, re.I):
        return True
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    return bool(lines) and "PASS" in lines[-1] and "FAIL" not in lines[-1]


def _hits(text: str, terms: list[str]) -> list[str]:
    low = text.lower()
    out = []
    for t in terms:
        tl = t.lower()
        if tl.isascii():
            if re.search(r"\b" + re.escape(tl.strip()) + r"\b", low):
                out.append(t.strip())
        elif tl in low:
            out.append(t.strip())
    return sorted(set(out))


def gate(brief: dict, *, factcheck_text: str | None = None, recent_briefs: list[dict] | None = None,
         sidecar: dict | None = None, synthetic_declared: bool | None = None, public_last_24h: int = 0,
         max_public_per_day: int = DEFAULT_MAX_PUBLIC_PER_DAY, upload_description: str | None = None) -> GateResult:
    r = GateResult(video=brief.get("id", "?"))
    side = sidecar or {}
    text = _text(brief)

    # --- copyright (AC-7)
    if not brief.get("rights_confirmed"):
        r.blocks.append("copyright: rights_confirmed is not true (own or license every asset)")
    music = brief.get("music", {}) or {}
    if music.get("source") == "file" and not side.get("music_licence"):
        r.blocks.append("copyright: music comes from a file but publish.json has no music_licence")
    for a in side.get("third_party_assets", []) or []:
        if not a.get("licence"):
            r.blocks.append(f"copyright: third-party asset without licence: {a.get('what', '?')}")
    if not any(x.startswith("copyright") for x in r.blocks):
        r.passes.append("copyright: rights confirmed, music " + (music.get("source") or "procedural"))

    # --- AI disclosure (AC-5) and AI persona on sensitive topics (AC-6)
    realistic = [k for k in ("realistic_presenter", "lip_sync", "realistic_generated_footage") if side.get(k)]
    declared = side.get("contains_synthetic_media", synthetic_declared)
    if realistic and declared is not True:
        r.blocks.append(f"AI disclosure: {', '.join(realistic)} needs containsSyntheticMedia=true (altered/synthetic label)")
    elif realistic:
        r.passes.append("AI disclosure: realistic synthetic content is declared")
    elif declared is not True:
        r.warns.append("AI disclosure: TTS narrator voice — declare containsSyntheticMedia=true to be safe (dashboard default)")
    else:
        r.passes.append("AI disclosure: declared")
    if side.get("realistic_presenter") or side.get("lip_sync"):
        hits = _hits(text, SENSITIVE_TOPIC_TERMS)
        if hits:
            r.blocks.append(f"inauthentic: AI presenter on a finance/health/legal topic ({', '.join(hits[:5])})")
    desc = upload_description if upload_description is not None else brief.get("description", "")
    if not any(re.search(p, desc, re.I) for p in AI_NOTE_PATTERNS):
        r.warns.append("AI disclosure: description has no AI-voice note (spec 002 AC-7)")

    # --- advertiser suitability (AC-8)
    hard = _hits(text, AD_BLOCK_TERMS)
    soft = _hits(text, AD_WARN_TERMS)
    if hard:
        r.blocks.append(f"ad suitability: not advertiser-friendly ({', '.join(hard)})")
    if soft:
        r.warns.append(f"ad suitability: may get limited ads, check context ({', '.join(soft)})")
    if not hard and not soft:
        r.passes.append("ad suitability: no flagged words")

    # --- made for kids
    if not isinstance(brief.get("made_for_kids"), bool):
        r.blocks.append("made for kids: answer missing")
    else:
        r.passes.append(f"made for kids: {brief['made_for_kids']}")

    # --- sources and fact-check (AC-9)
    if brief.get("kind", "factual") == "factual":
        srcs = brief.get("sources") or []
        if not srcs or any(not s.startswith("https://") for s in srcs):
            r.blocks.append("sources: factual video needs https sources")
        if not factcheck_passed(factcheck_text):
            r.blocks.append("fact-check: factcheck.md missing or not PASS")
        else:
            r.passes.append("fact-check: PASS")

    # --- inauthentic / repetitive content (AC-4) and volume (AC-10)
    worst = max(((similarity(brief, o), o.get("id", "?")) for o in (recent_briefs or []) if o.get("id") != brief.get("id")),
                default=(0.0, None))
    if worst[0] >= SIMILARITY_BLOCK and side.get("variant_of") == worst[1]:
        r.warns.append(f"repetitive: {worst[0]:.2f} similar to '{worst[1]}', declared as its format variant "
                       "(publish only one of them on the same channel, or make the cut add new value)")
    elif worst[0] >= SIMILARITY_BLOCK:
        r.blocks.append(f"inauthentic/repetitive: {worst[0]:.2f} similar to '{worst[1]}' (limit {SIMILARITY_BLOCK})")
    elif worst[1]:
        r.passes.append(f"originality: closest recent video '{worst[1]}' at {worst[0]:.2f}")
    if public_last_24h >= max_public_per_day:
        r.warns.append(f"volume: {public_last_24h} public uploads in 24 h (limit {max_public_per_day}); "
                       "mass output risks the repetitive-content policy")
    return r


# ---------- repo loader ----------

def gate_brief_dir(brief_dir: str | Path, *, root: Path | None = None, public_last_24h: int = 0,
                   synthetic_declared: bool | None = True, recent: int = 30) -> GateResult:
    """Gate a folder holding brief.json (+ factcheck.md, publish.json): explainers/<id>/ or a dashboard library folder."""
    d = Path(brief_dir)
    root = root or d.parent.parent
    if not (d / "brief.json").exists():
        r = GateResult(video=d.name)
        r.blocks.append(f"no brief.json in {d}: nothing to check")
        return r
    brief = json.loads((d / "brief.json").read_text(encoding="utf-8"))
    fc = (d / "factcheck.md").read_text(encoding="utf-8") if (d / "factcheck.md").exists() else None
    side_p = next((p for p in (d / "publish.json", root / "explainers" / str(brief.get("id")) / "publish.json") if p.exists()), None)
    side = json.loads(side_p.read_text(encoding="utf-8")) if side_p else {}
    others = []
    for p in sorted((root / "explainers").glob("*/brief.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:recent + 1]:
        try:
            o = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if o.get("channel") == brief.get("channel"):
            others.append(o)
    meta = root / "videos" / f"{brief.get('id')}.json"
    desc = None
    if meta.exists():
        try:
            desc = json.loads(meta.read_text(encoding="utf-8")).get("description")
        except ValueError:
            desc = None
    return gate(brief, factcheck_text=fc, recent_briefs=others, sidecar=side, synthetic_declared=synthetic_declared,
                public_last_24h=public_last_24h, upload_description=desc)
