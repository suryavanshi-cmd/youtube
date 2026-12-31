"""Retention, Marathi TTS pronunciation, and YT/IG UX audit for a brief (offline)."""
from __future__ import annotations

import re

from .brief import Brief
from .tts import spoken_text_for_scene

LATIN_ACRONYM = re.compile(r"\b(?:AI|CPU|GPU|RAM|SSD|TPU|API|FPS|LLM|USB|RTX)\b")
BORING_OPENERS = ("नमस्कार", "मित्रांनो", "आज आपण", "नमस्ते", "दोस्तों", "आज हम", "hello everyone", "welcome back", "today we")
CURIOSITY_MARKERS = (
    "पण", "थांबा", "पुढे", "गंमत", "ट्विस्ट", "रहस्य", "खरी", "खरा", "धक्का", "कसं", "का?", "?",
    "लेकिन", "रुको", "तभी", "फिर", "असली", "सच्चाई", "क्यों", "कैसे", "चमत्कार",
    "but", "wait", "then", "secret", "truth", "suddenly", "why", "how",
)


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

    if any(hook.voiceover.lstrip().lower().startswith(bad) for bad in BORING_OPENERS):
        warnings.append("scene 1 opens with greeting/filler ('नमस्कार'/'मित्रांनो'/'नमस्ते'/'hello'); start mid-hook instead")
    else:
        passed.append("scene 1 skips greeting filler")

    wide = brief.format.width > brief.format.height
    title_limit = 75 if wide else 65
    if len(brief.title) > title_limit:
        warnings.append(f"title is {len(brief.title)} chars; keep core Marathi curiosity hook within first {title_limit - 10} chars")

    prev_tpl = None
    unmapped_latin = []
    for i, s in enumerate(brief.scenes, 1):
        if s.template == prev_tpl:
            warnings.append(f"scene {i} repeats template '{s.template}' back-to-back")
        prev_tpl = s.template
        spoken = spoken_text_for_scene(brief, s)
        if brief.language == "mr" and LATIN_ACRONYM.search(spoken):
            unmapped_latin.append((i, LATIN_ACRONYM.findall(spoken)))

    if unmapped_latin:
        warnings.append(
            "unmapped Latin acronyms in TTS text (add spoken_voiceover or brief.pronunciation): "
            + ", ".join(f"scene {i}:{terms}" for i, terms in unmapped_latin[:5])
        )
    else:
        passed.append("all Marathi TTS scenes free of unmapped Latin tech acronyms")

    if brief.voice.provider in ("sarvam", "google") and not brief.scenes[0].voice_override:
        warnings.append("tip: set scene 1 voice_override={'rate': '+12%'} for faster urgent hook delivery")

    # Fast-pacing & curiosity-retention metrics (reported as score + actionable tips)
    tips: list[str] = []
    score = 100
    is_short = not wide and brief.format.max_seconds <= 120.0
    if is_short and hook.seconds > 3.2:
        score -= 12
        tips.append(f"tighten scene 1 hook from {hook.seconds}s to <=3.0s for instant scroll-stop")
    if is_short and (brief.voice.lead + brief.voice.tail) > 0.35:
        score -= 10
        tips.append(f"lead+tail is {brief.voice.lead + brief.voice.tail:.2f}s; use lead=0.08, tail=0.18 to cut dead air")
    slow_scenes = [i for i, s in enumerate(brief.scenes, 1) if is_short and s.seconds > 6.5]
    if slow_scenes:
        score -= min(15, 5 * len(slow_scenes))
        tips.append(f"scenes {slow_scenes} are >6.5s; split or tighten to 3.5-5.5s for faster momentum")
    mid_scenes = brief.scenes[1:-1] if len(brief.scenes) > 2 else []
    rehooks = sum(1 for s in mid_scenes if any(m in s.voiceover.lower() for m in CURIOSITY_MARKERS))
    if mid_scenes and rehooks < max(1, len(mid_scenes) // 3):
        score -= 12
        tips.append("add open-loop curiosity bridges every 2nd scene ('पण थांबा…', 'आता खरी गंमत बघा…')")
    if not brief.theme.fx.enabled and brief.theme.style != "archive":
        score -= 8
        tips.append("enable theme.fx (hook_punch + 3D backdrop) for stronger visual magnetism")
    cue_total = sum(len(s.cues) for s in brief.scenes)
    if cue_total == 0:
        score -= 8
        tips.append("add word-synced cues with micro-SFX (pop/whoosh/ding) to punctuate key facts")

    return {
        "id": brief.id,
        "aspect": "16:9" if wide else "9:16",
        "scenes": len(brief.scenes),
        "planned_seconds": round(brief.planned_seconds(), 2),
        "retention_score": max(0, score),
        "rehooks": rehooks,
        "cues": cue_total,
        "fx_enabled": bool(brief.theme.fx.enabled),
        "ok": not errors,
        "passed": passed,
        "warnings": warnings,
        "tips": tips,
        "errors": errors,
    }
