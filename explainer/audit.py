"""Retention, Marathi TTS pronunciation, and YT/IG UX audit for a brief (offline)."""
from __future__ import annotations

import re

from .brief import Brief
from .tts import spoken_text_for_scene

LATIN_ACRONYM = re.compile(r"\b(?:AI|CPU|GPU|RAM|SSD|TPU|API|FPS|LLM|USB|RTX)\b")
BORING_OPENERS = ("नमस्कार", "मित्रांनो", "आज आपण")


def audit_brief(brief: Brief) -> dict:
    """Inspect a Brief for hook quality, Marathi TTS safety, template pacing, and safe-zone rules."""
    errors: list[str] = []
    warnings: list[str] = []
    passed: list[str] = []

    if not brief.scenes:
        return {"id": brief.id, "ok": False, "errors": ["no scenes"], "warnings": [], "passed": []}

    hook = brief.scenes[0]
    if hook.seconds > 4.5:
        warnings.append(f"scene 1 hook is {hook.seconds}s (>4.5s risks early swipe-away)")
    else:
        passed.append(f"hook length {hook.seconds}s <= 4.5s")

    if any(hook.voiceover.lstrip().startswith(bad) for bad in BORING_OPENERS):
        warnings.append("scene 1 opens with greeting/filler ('नमस्कार'/'मित्रांनो'); start mid-hook instead")
    else:
        passed.append("scene 1 skips greeting filler")

    wide = brief.format.width > brief.format.height
    title_limit = 75 if wide else 65
    if len(brief.title) > title_limit:
        warnings.append(f"title is {len(brief.title)} chars; keep core Marathi curiosity hook within first {title_limit - 10} chars")

    prev_tpl = None
    unmapped_latin = []
    kalam_latin_5 = []
    for i, s in enumerate(brief.scenes, 1):
        if s.template == prev_tpl:
            warnings.append(f"scene {i} repeats template '{s.template}' back-to-back")
        prev_tpl = s.template
        if brief.theme.style == "cartoon" and "5" in s.ost:
            kalam_latin_5.append(i)
        spoken = spoken_text_for_scene(brief, s)
        if brief.language == "mr" and LATIN_ACRONYM.search(spoken):
            unmapped_latin.append((i, LATIN_ACRONYM.findall(spoken)))

    if kalam_latin_5:
        warnings.append(f"scenes {kalam_latin_5}: Latin '5' in ost looks like 'ऽ' in Kalam font; use Devanagari '५'")
    if unmapped_latin:
        warnings.append(
            "unmapped Latin acronyms in TTS text (add spoken_voiceover or brief.pronunciation): "
            + ", ".join(f"scene {i}:{terms}" for i, terms in unmapped_latin[:5])
        )
    else:
        passed.append("all Marathi TTS scenes free of unmapped Latin tech acronyms")

    if brief.voice.provider in ("sarvam", "google") and not brief.scenes[0].voice_override:
        warnings.append("tip: set scene 1 voice_override={'rate': '+6%'} for faster urgent hook delivery")

    return {
        "id": brief.id,
        "aspect": "16:9" if wide else "9:16",
        "scenes": len(brief.scenes),
        "planned_seconds": round(brief.planned_seconds(), 2),
        "ok": not errors,
        "passed": passed,
        "warnings": warnings,
        "errors": errors,
    }
