"""Good Teacher — 10x stylized 3D visual essay generator (inspired by @littlebitbetter7).

Produces hybrid 9:16 high-retention briefs alternating:
  - `html:three_good_teacher` (Three.js WebGL 3D NPR characters & metaphor stages)
  - `blender:gt_mentor_stage` & `blender:gt_metaphor_3d` (Blender 5.2 NPR hero shots)
  - `html:quote_card` & `html:outro_cta` (editorial mental-model lock-in + loop CTA)

Channel `good_teacher` stays disabled by default (credentials added later by owner).
Default voice uses free Microsoft Edge (`en-US-AndrewMultilingualNeural`) so previews
never spend paid TTS credits; pair with `MX_ALIGNER=tinyasr` for local word timing.

Usage:
  python -m factory.topics.good_teacher --all
  python -m factory.topics.good_teacher --episode compound-trap
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from explainer.brief import Brief, check_channel, check_templates
from explainer.paths import ROOT

GOOD_TEACHER_THEME = {
    "style": "neon",
    "bg": "#090E1A",
    "primary": "#00D4FF",
    "accent": "#FFB703",
    "good": "#22C55E",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "grid": False,
    "fx": {
        "enabled": True,
        "three": False,
        "hook_punch": True,
        "intensity": 1.0,
    },
}


def _base_brief(
    *,
    brief_id: str,
    title: str,
    title_variants: list[str],
    description: str,
    tags: list[str],
    sources: list[str],
    scenes: list[dict[str, Any]],
    bpm: int = 114,
    key: str = "A minor",
    mood: str = "pulse",
) -> dict[str, Any]:
    return {
        "id": brief_id,
        "channel": "good_teacher",
        "language": "en",
        "kind": "factual",
        "title": title,
        "title_variants": title_variants,
        "description": description,
        "strategy": "good_teacher_3d_npr",
        "platform": "both",
        "tags": tags,
        "sources": sources,
        "rights_confirmed": True,
        "made_for_kids": False,
        "synthetic_media_reviewed": True,
        "format": {
            "width": 1080,
            "height": 1920,
            "fps": 30,
            "max_seconds": 60.0,
        },
        "voice": {
            "provider": "edge",
            "voice": "en-US-AndrewMultilingualNeural",
            "rate": "+8%",
            "pitch": "+0Hz",
            "lead": 0.08,
            "tail": 0.18,
        },
        "music": {
            "source": "procedural",
            "bpm": bpm,
            "key": key,
            "mood": mood,
            "volume": 0.24,
            "duck": True,
        },
        "theme": GOOD_TEACHER_THEME,
        "host": {"enabled": False},
        "captions": {
            "enabled": True,
            "max_chars": 22,
            "karaoke": True,
            "ost": True,
        },
        "scenes": scenes,
    }


def build_compound_trap() -> dict[str, Any]:
    """Episode 1: Why Working Harder Keeps You Broke (The Leverage Equation)."""
    sources = [
        "https://en.wikipedia.org/wiki/Compound_interest",
        "https://en.wikipedia.org/wiki/Pareto_principle",
        "https://en.wikipedia.org/wiki/Lever",
    ]
    scenes = [
        {
            "name": "HookParadox",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 3.0,
            "ost": "Working Harder = Trap?",
            "voiceover": "Working harder is the exact trap keeping smart people broke!",
            "voice_override": {"rate": "+12%"},
            "cues": [{"id": "trap_hit", "word": "trap", "action": "impact", "sfx": "thud"}],
            "params": {
                "stage": "hook_paradox",
                "world": "obsidian",
                "whip": True,
                "cam": {"from": [-20, 9, 6.2, 1.45], "to": [10, 11, 5.0, 1.5]},
                "badge": "GOOD TEACHER",
                "big": "THE EFFORT TRAP",
            },
        },
        {
            "name": "TreadmillBlender",
            "engine": "blender",
            "template": "gt_metaphor_3d",
            "seconds": 4.6,
            "ost": "Linear Effort = 0% Escape",
            "voiceover": "Wait — when you only trade hours for money, you sprint faster on a treadmill going nowhere.",
            "cues": [{"id": "tm_whoosh", "word": "Wait", "action": "pulse", "sfx": "whoosh"}],
            "params": {
                "mode": "treadmill",
                "world": "obsidian",
                "label": "0% ESCAPE",
            },
        },
        {
            "name": "LeverageScale3D",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 4.8,
            "ost": "The Leverage Multiplier",
            "voiceover": "But Archimedes proved one small lever moves a boulder — in modern life, code, media, and systems are your lever!",
            "cues": [
                {"id": "lever_but", "word": "But", "action": "pulse", "sfx": "whoosh"},
                {"id": "lever_pop", "word": "lever", "action": "burst", "sfx": "ding"},
            ],
            "params": {
                "stage": "leverage_scale",
                "world": "editorial",
                "cam": {"from": [18, 10, 6.0, 1.35], "to": [-14, 12, 5.2, 1.42]},
                "badge": "MENTAL MODEL",
                "sub": "HOURS vs. LEVERAGE",
            },
        },
        {
            "name": "NovaHeroBoard",
            "engine": "blender",
            "template": "gt_mentor_stage",
            "seconds": 4.8,
            "ost": "1% Better Every Day = 37.7x",
            "voiceover": "Here is the math secret most people miss: improving a system just 1% daily compounds to 37.7x in one year!",
            "cues": [{"id": "math_ding", "word": "secret", "action": "burst", "sfx": "ding"}],
            "params": {
                "world": "obsidian",
                "mood": "teach",
                "label": "1% DAILY",
                "metric": "37.7x",
            },
        },
        {
            "name": "CompoundStairs3D",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 4.8,
            "ost": "Why It Feels Invisible",
            "voiceover": "Then why do most people quit? Because compounding looks flat at first before exploding vertically overnight!",
            "cues": [{"id": "stair_pop", "word": "exploding", "action": "impact", "sfx": "pop"}],
            "params": {
                "stage": "compound_stairs",
                "world": "obsidian",
                "cam": {"from": [-22, 12, 6.6, 1.55], "to": [16, 14, 5.6, 1.85]},
                "badge": "COMPOUNDING",
            },
        },
        {
            "name": "IcebergSystems",
            "engine": "blender",
            "template": "gt_metaphor_3d",
            "seconds": 4.6,
            "ost": "10% Luck · 90% Systems",
            "voiceover": "Everyone cheers the 10% tip above water, while 90% of real wealth is built silently beneath the surface.",
            "cues": [{"id": "ice_ding", "word": "silently", "action": "glow", "sfx": "ding"}],
            "params": {
                "mode": "iceberg",
                "world": "editorial",
                "top_label": "10% RESULTS",
                "bot_label": "90% SYSTEMS",
            },
        },
        {
            "name": "MentalModelTakeaway",
            "engine": "html",
            "template": "quote_card",
            "seconds": 4.6,
            "ost": "Good Teacher Rule #1",
            "voiceover": "Stop chasing harder hours. Build one repeatable skill or asset that works even while you sleep!",
            "cues": [{"id": "rule_ding", "word": "asset", "action": "highlight", "sfx": "ding"}],
            "params": {
                "text": "Don't multiply your hours. Multiply your leverage — let systems compound for you.",
                "highlight": ["Multiply your leverage", "systems compound"],
                "by": "— Good Teacher Mental Models",
            },
        },
        {
            "name": "OutroLoop",
            "engine": "html",
            "template": "outro_cta",
            "seconds": 3.8,
            "ost": "Upgrade Your Mind Daily",
            "voiceover": "Follow Good Teacher — and remember why working harder without leverage keeps you trapped!",
            "cues": [{"id": "cta_pop", "word": "Good", "action": "pop", "sfx": "pop"}],
            "params": {
                "channel": "GOOD TEACHER",
                "line": "3D mental models for wealth, focus & mastery",
                "button": "SUBSCRIBE",
                "icon": "bulb",
            },
        },
    ]
    return _base_brief(
        brief_id="good-teacher-compound-trap",
        title="Why Working Harder Keeps You Broke (The 37.7x Leverage Rule)",
        title_variants=[
            "Once You See This 3D Leverage Rule, You'll Stop Chasing Hours",
            "The 1% Compounding Trap Nobody Explains Clearly #Shorts",
        ],
        description=(
            "Working harder without leverage is like sprinting on a treadmill.\n"
            "Professor Nova breaks down the 3D mathematics of leverage, compounding (1.01^365 = 37.78x), "
            "and why invisible systems drive 90% of long-term freedom.\n\n"
            "Visuals: Original 3D Three.js WebGL + Blender NPR animation. "
            "Alignment: TelegramMessenger/TinyASR ready.\n\n"
            "#GoodTeacher #MentalModels #Compounding #Leverage #SelfImprovement #3DAnimation #Shorts"
        ),
        tags=["Good Teacher", "Mental Models", "Compounding", "Leverage", "Financial Literacy", "Self Improvement", "3D Animation", "Shorts"],
        sources=sources,
        scenes=scenes,
    )


def build_dopamine_reset() -> dict[str, Any]:
    """Episode 2: Why Your Brain Sabotages Focus (And The 10-Minute Fix)."""
    sources = [
        "https://en.wikipedia.org/wiki/Dopamine",
        "https://en.wikipedia.org/wiki/Attention_span",
        "https://en.wikipedia.org/wiki/Flow_(psychology)",
    ]
    scenes = [
        {
            "name": "HookSabotage",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 3.0,
            "ost": "Your Brain Is Hijacked?",
            "voiceover": "You aren't lazy — your brain's dopamine loop sabotages your focus before you even begin!",
            "voice_override": {"rate": "+12%"},
            "cues": [{"id": "hook_hit", "word": "sabotages", "action": "impact", "sfx": "thud"}],
            "params": {
                "stage": "hook_paradox",
                "world": "obsidian",
                "whip": True,
                "cam": {"from": [20, 10, 6.2, 1.45], "to": [-10, 11, 5.0, 1.5]},
                "badge": "BRAIN SCIENCE",
                "big": "DOPAMINE TRAP",
            },
        },
        {
            "name": "IcebergWillpower",
            "engine": "blender",
            "template": "gt_metaphor_3d",
            "seconds": 4.6,
            "ost": "Willpower Isn't Enough",
            "voiceover": "Wait — trying to force focus with raw willpower fights only 10% of the iceberg while 90% craves cheap scrolls.",
            "cues": [{"id": "wait_whoosh", "word": "Wait", "action": "pulse", "sfx": "whoosh"}],
            "params": {
                "mode": "iceberg",
                "world": "obsidian",
                "top_label": "10% WILLPOWER",
                "bot_label": "90% DOPAMINE",
            },
        },
        {
            "name": "MindVaultClear",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 4.8,
            "ost": "Silence The Noise First",
            "voiceover": "But the truth is simple: strip away digital noise for 10 quiet minutes, and your baseline motivation resets!",
            "cues": [
                {"id": "vault_but", "word": "truth", "action": "burst", "sfx": "ding"},
                {"id": "vault_pop", "word": "10", "action": "pulse", "sfx": "pop"},
            ],
            "params": {
                "stage": "mind_vault",
                "world": "obsidian",
                "cam": {"from": [-18, 9, 5.9, 1.48], "to": [16, 12, 5.1, 1.55]},
                "badge": "10-MINUTE RESET",
            },
        },
        {
            "name": "NovaEditorialTeach",
            "engine": "blender",
            "template": "gt_mentor_stage",
            "seconds": 4.8,
            "ost": "The 10-Minute Friction Rule",
            "voiceover": "Here is the secret: make distractions 20 seconds harder to reach and make deep work one click away!",
            "cues": [{"id": "sec_ding", "word": "secret", "action": "burst", "sfx": "ding"}],
            "params": {
                "world": "editorial",
                "mood": "teach",
                "label": "DEEP FOCUS",
                "metric": "10 MIN",
            },
        },
        {
            "name": "HoloBoardFocus",
            "engine": "html",
            "template": "three_good_teacher",
            "seconds": 4.8,
            "ost": "Flow Multiplies Output",
            "voiceover": "Then watch what happens: once you cross minute 15, flow state locks in and hard tasks feel effortless!",
            "cues": [{"id": "flow_ding", "word": "flow", "action": "burst", "sfx": "ding"}],
            "params": {
                "stage": "chalk_holo_board",
                "world": "obsidian",
                "board_title": "FLOW MULTIPLIER",
                "board_metric": "5x OUTPUT",
                "board_accent": "#00D4FF",
                "cam": {"from": [16, 9, 5.8, 1.48], "to": [-12, 11, 5.0, 1.52]},
            },
        },
        {
            "name": "StairsBlender",
            "engine": "blender",
            "template": "gt_metaphor_3d",
            "seconds": 4.6,
            "ost": "Stack One Quiet Block Daily",
            "voiceover": "One distraction-free hour every morning stacks faster than ten scattered hours of multitasking.",
            "cues": [{"id": "stack_pop", "word": "stacks", "action": "pulse", "sfx": "pop"}],
            "params": {
                "mode": "stairs",
                "world": "obsidian",
            },
        },
        {
            "name": "FocusTakeaway",
            "engine": "html",
            "template": "quote_card",
            "seconds": 4.6,
            "ost": "Good Teacher Rule #2",
            "voiceover": "Protect your first ten minutes of boredom — clarity lives right on the other side of silence!",
            "cues": [{"id": "clar_ding", "word": "clarity", "action": "highlight", "sfx": "ding"}],
            "params": {
                "text": "Don't fight willpower. Redesign your friction — 10 quiet minutes unlock deep flow.",
                "highlight": ["Redesign your friction", "10 quiet minutes", "deep flow"],
                "by": "— Good Teacher Psychology",
            },
        },
        {
            "name": "OutroLoop",
            "engine": "html",
            "template": "outro_cta",
            "seconds": 3.8,
            "ost": "Master Your Attention",
            "voiceover": "Subscribe to Good Teacher — and fix the hidden loop that sabotages your focus!",
            "cues": [{"id": "cta_pop", "word": "Subscribe", "action": "pop", "sfx": "pop"}],
            "params": {
                "channel": "GOOD TEACHER",
                "line": "10x 3D visual essays on focus, wealth & psychology",
                "button": "SUBSCRIBE",
                "icon": "brain",
            },
        },
    ]
    return _base_brief(
        brief_id="good-teacher-dopamine-reset",
        title="Why Your Brain Sabotages Focus (The 10-Minute Dopamine Fix)",
        title_variants=[
            "You're Not Lazy — Fix This 10-Minute Dopamine Loop #Shorts",
            "How 10 Quiet Minutes Unlock 5x Deep Focus (3D Breakdown)",
        ],
        description=(
            "Why does starting deep work feel impossible? Professor Nova visualizes the dopamine trap "
            "and the 10-minute friction reset in stylized 3D NPR animation.\n\n"
            "Visuals: Original 3D Three.js WebGL + Blender NPR animation.\n\n"
            "#GoodTeacher #Focus #Dopamine #Psychology #Productivity #3DAnimation #Shorts"
        ),
        tags=["Good Teacher", "Dopamine Reset", "Focus", "Deep Work", "Psychology", "Self Improvement", "3D Animation", "Shorts"],
        sources=sources,
        scenes=scenes,
        bpm=112,
        key="D minor",
        mood="pulse",
    )


EPISODES = {
    "compound-trap": build_compound_trap,
    "dopamine-reset": build_dopamine_reset,
}


def write_episode(episode: str, out_root: Path | None = None) -> Path:
    data = EPISODES[episode]()
    brief = Brief.model_validate(data)
    check_templates(brief)
    check_channel(brief)
    root = out_root or (ROOT / "explainers")
    dst = root / brief.id / "brief.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dst


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate Good Teacher 10x 3D hybrid explainer briefs.")
    ap.add_argument("--episode", choices=sorted(EPISODES))
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    eps = sorted(EPISODES) if (args.all or not args.episode) else [args.episode]
    for ep in eps:
        p = write_episode(ep)
        print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
