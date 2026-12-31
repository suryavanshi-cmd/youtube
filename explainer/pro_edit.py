"""Pro-level video editing, hook engineering, and FFmpeg cinematic post-production.

Engineered for the **Good Teacher** channel (10x stylized upgrade of @littlebitbetter7):
  1. 0–3s Scroll-Stop Hook Architecture:
     - Counter-intuitive paradox opening (zero greetings like "Hey guys" / "Welcome back")
     - Visual pattern interrupt + audio impact hit within the first 0.8s
     - Clear value promise before second 8
  2. Retention Pacing & Pattern Interrupts:
     - Visual state shift or camera punch every 3–5 seconds
     - Curiosity re-hooks at ~25%, ~55%, ~80% of runtime
     - Automatic word-anchored micro-SFX cue planner (`thud`, `whoosh`, `pop`, `ding`, `tick`)
  3. Pro FFmpeg Post-Production Finishing (`build_grade_filter`, `polish_video`):
     - Cinematic warm-key / cool-shadow color grading (`eq`, `colorbalance`)
     - Subtle organic 35mm film grain (`noise`) + subtle edge vignette (`vignette`)
     - Micro-sharpening (`unsharp`) for crisp 3D outlines on mobile screens
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from .brief import Brief, load as load_brief
from .paths import ffmpeg_bin

# Pro color grade presets (pure FFmpeg filter expressions, 100% deterministic)
GRADE_PRESETS: dict[str, dict[str, Any]] = {
    "good_teacher_cinematic": {
        "description": "Warm amber highlights, deep obsidian-teal shadows, subtle 35mm grain & crisp outline pop.",
        "eq": "contrast=1.06:brightness=0.01:saturation=1.10",
        "colorbalance": "rs=-0.02:gs=0.00:bs=0.04:rh=0.04:gh=0.01:bh=-0.03",
        "unsharp": "5:5:0.45:5:5:0.0",
        "grain": 4,
        "vignette": "PI/6",
    },
    "good_teacher_museum_warm": {
        "description": "Bright editorial museum cream look (10x Little Bit Better) with tactile warmth.",
        "eq": "contrast=1.04:brightness=0.015:saturation=1.06",
        "colorbalance": "rs=0.01:gs=0.00:bs=-0.01:rh=0.03:gh=0.01:bh=-0.02",
        "unsharp": "5:5:0.35:5:5:0.0",
        "grain": 3,
        "vignette": "PI/7",
    },
    "arcane_dramatic": {
        "description": "High-contrast painterly teal/gold dramatic look for intense paradox hooks.",
        "eq": "contrast=1.10:brightness=-0.01:saturation=1.14",
        "colorbalance": "rs=-0.04:gs=0.01:bs=0.06:rh=0.06:gh=0.02:bh=-0.04",
        "unsharp": "5:5:0.55:5:5:0.0",
        "grain": 6,
        "vignette": "PI/5",
    },
}

HOOK_TRIGGER_WORDS = {
    "wrong", "lie", "trap", "broke", "secret", "never", "stop", "myth",
    "hack", "paradox", "illusion", "mistake", "sabotages", "backwards",
    "गलत", "जाल", "रहस्य", "चूक", "गुपित",
}

PIVOT_WORDS = {
    "but": "whoosh",
    "wait": "thud",
    "until": "whoosh",
    "instead": "pop",
    "secret": "ding",
    "truth": "ding",
    "trap": "thud",
    "leverage": "ding",
    "compound": "ding",
    "multiplier": "ding",
    "dopamine": "pop",
    "focus": "ding",
    "free": "ding",
    "10x": "thud",
    "1%": "pop",
}


def build_grade_filter(preset: str = "good_teacher_cinematic", *, grain: bool = True, vignette: bool = True) -> str:
    """Return a deterministic FFmpeg video filter chain for pro finishing."""
    if preset not in GRADE_PRESETS:
        raise ValueError(f"Unknown grade preset '{preset}'. Choose from: {sorted(GRADE_PRESETS)}")
    cfg = GRADE_PRESETS[preset]
    parts = [
        f"eq={cfg['eq']}",
        f"colorbalance={cfg['colorbalance']}",
        f"unsharp={cfg['unsharp']}",
    ]
    if grain and cfg["grain"] > 0:
        parts.append(f"noise=alls={cfg['grain']}:allf=t+u")
    if vignette and cfg["vignette"]:
        parts.append(f"vignette={cfg['vignette']}")
    parts.append("format=yuv420p")
    return ",".join(parts)


def suggest_hook_cues(voiceover: str, *, scene_index: int = 0) -> list[dict[str, Any]]:
    """Suggest word-anchored micro-SFX & visual punch cues for a scene voiceover."""
    tokens = re.findall(r"[A-Za-z0-9%\u0900-\u097f]+", voiceover)
    cues: list[dict[str, Any]] = []
    seen_words: set[str] = set()
    for tok in tokens:
        low = tok.lower()
        if low in PIVOT_WORDS and low not in seen_words:
            seen_words.add(low)
            sfx = PIVOT_WORDS[low]
            action = "impact" if (scene_index == 0 and len(cues) == 0) else ("burst" if sfx == "ding" else "pulse")
            cues.append({"id": f"s{scene_index + 1}_{low}", "word": tok, "occurrence": 1, "action": action, "sfx": sfx})
            if len(cues) >= 2:
                break
    return cues


def audit_pro_hooks(brief: Brief) -> dict[str, Any]:
    """Deep pro-editor retention audit for Good Teacher videos (beyond base audit.py)."""
    findings: list[str] = []
    strengths: list[str] = []
    score = 100

    if not brief.scenes:
        return {"ok": False, "pro_hook_score": 0, "findings": ["empty brief"], "strengths": []}

    # 1. Cold-open 0-3s hook inspection
    s1 = brief.scenes[0]
    s1_words = {w.lower().strip(".,?!—-") for w in s1.voiceover.split()}
    if s1.seconds <= 3.2:
        strengths.append(f"0-3s scroll-stop hook duration ({s1.seconds}s)")
    else:
        score -= 15
        findings.append(f"Hook scene is {s1.seconds}s; tighten to <=3.2s")

    if s1_words & HOOK_TRIGGER_WORDS or "?" in s1.voiceover:
        strengths.append("Counter-intuitive curiosity/paradox trigger in Scene 1")
    else:
        score -= 12
        findings.append("Scene 1 lacks a sharp counter-intuitive/curiosity trigger word or question")

    if s1.cues:
        strengths.append(f"Scene 1 has {len(s1.cues)} audio-visual hook punch cue(s)")
    else:
        score -= 10
        findings.append("Add an impact/thud cue in Scene 1 for immediate pattern interrupt")

    # 2. Pattern-interrupt cadence (average scene duration <= 5.2s for Shorts)
    wide = brief.format.width > brief.format.height
    avg_dur = brief.planned_seconds() / max(1, len(brief.scenes))
    if not wide:
        if avg_dur <= 5.2:
            strengths.append(f"Fast pattern-interrupt pacing (avg {avg_dur:.2f}s/scene)")
        else:
            score -= 10
            findings.append(f"Avg scene length {avg_dur:.2f}s > 5.2s; add visual beats or camera shifts")

    # 3. 3D Engine hybrid variety (Three.js + Blender)
    engines = {s.engine for s in brief.scenes}
    templates = {s.template for s in brief.scenes}
    if "blender" in engines and "html" in engines:
        strengths.append("Hybrid 3D pipeline active (Three.js WebGL + Blender NPR 3D)")
    elif any(t.startswith("three_") for t in templates):
        strengths.append("Stylized 3D WebGL engine active")

    # 4. Seamless loop / strong payoff CTA
    last = brief.scenes[-1]
    if last.template == "outro_cta" and last.cues:
        strengths.append("Final scene has cue-punched CTA / retention loop")
    else:
        score -= 6
        findings.append("Finish with a cue-punched outro_cta or loop bridge")

    # 5. SFX cue density (at least 1 cue per scene on average)
    total_cues = sum(len(s.cues) for s in brief.scenes)
    if total_cues >= len(brief.scenes):
        strengths.append(f"High tactile SFX density ({total_cues} cues across {len(brief.scenes)} scenes)")
    else:
        score -= 8
        findings.append(f"Only {total_cues} cues for {len(brief.scenes)} scenes; target >= 1 cue/scene")

    return {
        "id": brief.id,
        "ok": score >= 80,
        "pro_hook_score": max(0, score),
        "avg_scene_seconds": round(avg_dur, 2),
        "engines": sorted(engines),
        "cue_count": total_cues,
        "strengths": strengths,
        "findings": findings,
    }


def polish_video(
    src_mp4: Path,
    dst_mp4: Path,
    *,
    preset: str = "good_teacher_cinematic",
    grain: bool = True,
    vignette: bool = True,
    crf: int = 18,
) -> Path:
    """Apply pro color grading, subtle 35mm grain, sharpening, and vignette via FFmpeg."""
    src_mp4 = Path(src_mp4)
    dst_mp4 = Path(dst_mp4)
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    vf = build_grade_filter(preset, grain=grain, vignette=vignette)
    cmd = [
        ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src_mp4),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(dst_mp4),
    ]
    subprocess.run(cmd, check=True)
    return dst_mp4


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pro hook audit and FFmpeg cinematic finishing for Good Teacher.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_aud = sub.add_parser("audit", help="Run pro hook & retention audit on a brief")
    p_aud.add_argument("brief", type=Path)
    p_pol = sub.add_parser("polish", help="Color-grade and finish an assembled MP4")
    p_pol.add_argument("src", type=Path)
    p_pol.add_argument("dst", type=Path)
    p_pol.add_argument("--preset", choices=sorted(GRADE_PRESETS), default="good_teacher_cinematic")
    p_pol.add_argument("--no-grain", action="store_true")
    p_pol.add_argument("--no-vignette", action="store_true")
    p_flt = sub.add_parser("filter", help="Print the FFmpeg filtergraph string for a preset")
    p_flt.add_argument("--preset", choices=sorted(GRADE_PRESETS), default="good_teacher_cinematic")

    args = ap.parse_args(argv)
    if args.cmd == "audit":
        b = load_brief(args.brief)
        rep = audit_pro_hooks(b)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if rep["ok"] else 1
    if args.cmd == "filter":
        print(build_grade_filter(args.preset))
        return 0
    if args.cmd == "polish":
        out = polish_video(args.src, args.dst, preset=args.preset, grain=not args.no_grain, vignette=not args.no_vignette)
        print(f"polished -> {out}")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
