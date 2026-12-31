"""On-demand 20-Department Studio Agent Router & xQcow1 Prompt Translator.

Loads `studio/registry.json` (all 20 departments, 200+ roles, activation triggers,
and executable scripts) and activates ONLY the departments required for a prompt.

Usage:
  python -m studio.orchestrator route "fix rim lighting and TinyASR lip-sync on scene 2"
  python -m studio.orchestrator xqc "MEGACOOK make a 45s Good Teacher video on compounding with crazy hooks"
  python -m studio.orchestrator roster
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

STUDIO_DIR = Path(__file__).resolve().parent
ROOT_DIR = STUDIO_DIR.parent
REGISTRY_PATH = STUDIO_DIR / "registry.json"

# Colloquial xQc-style phrase -> technical studio spec translation table
XQC_VOCAB_MAP: list[tuple[re.Pattern[str], str, list[str]]] = [
    (re.compile(r"\b(hook|scroll.?stop|boring|viral|retention|punchy|crazy hooks?)\b", re.I),
     "Enforce 0-3s counter-intuitive paradox hook, whip:true, scene1 <=3.0s, sfx:'thud', mid-video re-hooks, pro_edit audit >=95.",
     ["02-story-script", "14-video-editing-mograph", "15-audio-music-voice"]),
    (re.compile(r"\b(3d|character|nova|learner|littlebitbetter|avatar|rig|pose|lip.?sync|viseme)\b", re.I),
     "Use stylized NPR 3D Professor Nova + Learner (`html:three_good_teacher` & `blender:gt_mentor_stage`) with speech-synced mouth visemes.",
     ["03-visual-dev-art-direction", "05-3d-modeling", "07-rigging", "08-animation", "16-stylized-npr-specialists"]),
    (re.compile(r"\b(bob|pipe|prop|glb|cad|mesh|watertight)\b", re.I),
     "Author/validate `.pipe` prop via `explainer.bob_bridge` (~1ms watertight check) and export `.glb` for Blender/Three.js.",
     ["05-3d-modeling", "17-software-pipeline"]),
    (re.compile(r"\b(tinyasr|asr|align|caption|subtitle|voice|audio|sfx|music|foley|dictat)\b", re.I),
     "Run local `TelegramMessenger/TinyASR` (`explainer.tinyasr_align`) for word timestamps, karaoke ASS captions, and sidechain-ducked −14 LUFS mix.",
     ["15-audio-music-voice", "14-video-editing-mograph"]),
    (re.compile(r"\b(light|rim|glow|shader|npr|cel|toon|painterly|arcane|pixar|lookdev|flat)\b", re.I),
     "Apply 3-point warm-key/cool-fill/gold-rim lighting, Fresnel rim shader, Solidify/inverted-hull ink outlines, and `good_teacher_cinematic` grade.",
     ["06-texturing-materials", "10-lighting", "16-stylized-npr-specialists", "13-compositing-post"]),
    (re.compile(r"\b(camera|zoom|whip|dolly|orbit|dof|lens|shot|block|previs)\b", re.I),
     "Choreograph dynamic camera push-in/orbit/whip-zoom with shallow DoF f/3.2 and beat-synced cue punch.",
     ["04-previsualization", "09-cinematography-camera"]),
    (re.compile(r"\b(particle|spark|smoke|water|ice|cloth|scarf|vfx|sim|shatter)\b", re.I),
     "Use deterministic pure-function-of-t particle motes, shatter shards, cloth scarf wave, or water/iceberg shaders.",
     ["11-vfx-simulation", "12-rendering"]),
    (re.compile(r"\b(render|blender|eevee|cycles|three\.?js|webgl|fps|fast|speed|gpu|metal|ffmpeg|grade|grain)\b", re.I),
     "Render hybrid Three.js WebGL + Blender 5.2 EEVEE Metal (`MX_BLENDER_SCALE=0.5` preview), finish with `explainer.pro_edit` FFmpeg grade.",
     ["12-rendering", "13-compositing-post", "17-software-pipeline"]),
    (re.compile(r"\b(qa|test|check|audit|bug|fix|verify|still|contact sheet)\b", re.I),
     "Run `explainer validate`, render visual PNG stills, inspect frames, verify purity/determinism, LUFS −14±2, and unit tests.",
     ["19-quality-assurance"]),
    (re.compile(r"\b(publish|upload|youtube|thumbnail|title|seo|tags|channel|metadata|short|reel)\b", re.I),
     "Generate A/B title variants, cover thumbnails, and private-only upload metadata (NEVER invoke upload.py without explicit approval).",
     ["20-publishing-distribution"]),
]

XQC_VERBS = {
    "MEGACOOK": [
        "01-executive-leadership", "02-story-script", "03-visual-dev-art-direction",
        "05-3d-modeling", "08-animation", "09-cinematography-camera", "10-lighting",
        "12-rendering", "13-compositing-post", "14-video-editing-mograph",
        "15-audio-music-voice", "16-stylized-npr-specialists", "18-ai-multi-agent-system",
        "19-quality-assurance", "20-publishing-distribution",
    ],
    "SWARM IT": ["01-executive-leadership", "18-ai-multi-agent-system", "17-software-pipeline", "19-quality-assurance"],
    "HOOK IT": ["02-story-script", "14-video-editing-mograph", "15-audio-music-voice", "20-publishing-distribution"],
    "LOOKDEV IT": ["03-visual-dev-art-direction", "06-texturing-materials", "10-lighting", "16-stylized-npr-specialists", "19-quality-assurance"],
    "BOB IT": ["05-3d-modeling", "17-software-pipeline", "19-quality-assurance"],
    "SYNC IT": ["15-audio-music-voice", "08-animation", "14-video-editing-mograph"],
    "QA IT": ["19-quality-assurance", "12-rendering", "13-compositing-post"],
}


def load_registry() -> dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def route_prompt(prompt: str, *, max_agents: int = 8) -> dict[str, Any]:
    """Activate ONLY the departments required for a task based on trigger scoring."""
    reg = load_registry()
    text = prompt.lower()
    upper = prompt.upper()

    # Detect explicit xQc command verb
    matched_verb = None
    forced_ids: list[str] = []
    for verb, depts in XQC_VERBS.items():
        if verb in upper:
            matched_verb = verb
            forced_ids = list(depts)
            break

    scored: list[tuple[int, dict[str, Any]]] = []
    for dept in reg["departments"]:
        score = 0
        if dept["id"] in forced_ids:
            score += 10
        for kw in dept.get("triggers", []):
            if kw.lower() in text:
                score += 3
        for role in dept.get("roles", []):
            if role.lower() in text:
                score += 5
        if score > 0:
            scored.append((score, dept))

    # Always include Executive Leadership (01) when coordinating >= 3 departments
    scored.sort(key=lambda pair: (-pair[0], pair[1]["number"]))
    limit = max(max_agents, len(forced_ids))
    selected = [d for _, d in scored[:limit]]

    if not selected:
        # Fallback: Executive Leadership + AI Multi-Agent Orchestrator to triage
        by_id = {d["id"]: d for d in reg["departments"]}
        selected = [by_id["01-executive-leadership"], by_id["18-ai-multi-agent-system"]]
    elif len(selected) >= 3 and all(d["id"] != "01-executive-leadership" for d in selected):
        by_id = {d["id"]: d for d in reg["departments"]}
        selected.insert(0, by_id["01-executive-leadership"])

    return {
        "prompt": prompt,
        "xqc_verb": matched_verb,
        "activated_count": len(selected),
        "total_departments": len(reg["departments"]),
        "departments": [
            {
                "id": d["id"],
                "name": d["name"],
                "skill_path": d["skill_path"],
                "lead_role": d["roles"][0],
                "role_count": len(d["roles"]),
                "scripts": d.get("scripts", []),
            }
            for d in selected
        ],
    }


def xqc_translate_prompt(raw_prompt: str, *, anchor: str = "explainers/good-teacher-compound-trap/brief.json") -> dict[str, Any]:
    """Translate raw xQc-style stream-of-consciousness prompt into an Anchor+Delta+Scope-Lock spec."""
    translations: list[str] = []
    extra_depts: list[str] = []
    for pat, tech_spec, depts in XQC_VOCAB_MAP:
        if pat.search(raw_prompt):
            translations.append(tech_spec)
            extra_depts.extend(depts)
    routed = route_prompt(raw_prompt)
    dept_ids = list(dict.fromkeys([d["id"] for d in routed["departments"]] + extra_depts))

    # Non-destructive git checkpoint summary (read-only)
    git_head = "unknown"
    try:
        git_head = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT_DIR, text=True).strip()
    except Exception:  # noqa: BLE001
        pass

    return {
        "protocol": "xQcow1-Anchor-Delta-ScopeLock",
        "raw_prompt": raw_prompt,
        "xqc_verb": routed["xqc_verb"] or "SLICE IT",
        "pre_flight_git_head": git_head,
        "anchor": anchor,
        "technical_deltas": translations or [
            "Execute targeted improvement on anchor, inspect visual PNG still, and verify unit tests."
        ],
        "scope_lock": [
            "Do NOT modify unrelated existing channels or delete legacy pipelines.",
            "Do NOT run upload.py or spend paid TTS/API credits without explicit owner approval.",
            "Context-rot nuke rule: if QA fails twice on the same defect, respawn clean from spec.",
        ],
        "activated_departments": dept_ids,
        "verification_gate": [
            "python -m explainer validate <brief>",
            "python -m explainer.pro_edit audit <brief>",
            "python -m explainer still <brief> --scene 1 --t 1.2 (visually inspect PNG)",
            "python -m unittest discover -s tests",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Good Teacher 20-Department Studio Orchestrator & xQc Translator.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_r = sub.add_parser("route", help="Route a task prompt to only the required departments")
    p_r.add_argument("prompt")
    p_r.add_argument("--max-agents", type=int, default=8)
    p_x = sub.add_parser("xqc", help="Translate an xQcow1 prompt into an Anchor+Delta+Scope-Lock plan")
    p_x.add_argument("prompt")
    p_x.add_argument("--anchor", default="explainers/good-teacher-compound-trap/brief.json")
    sub.add_parser("roster", help="Show summary of all 20 departments and 200+ roles")

    args = ap.parse_args(argv)
    if args.cmd == "route":
        print(json.dumps(route_prompt(args.prompt, max_agents=args.max_agents), indent=2))
        return 0
    if args.cmd == "xqc":
        print(json.dumps(xqc_translate_prompt(args.prompt, anchor=args.anchor), indent=2))
        return 0
    if args.cmd == "roster":
        reg = load_registry()
        total_roles = sum(len(d["roles"]) for d in reg["departments"])
        print(f"Good Teacher Studio: {len(reg['departments'])} departments, {total_roles} specialized roles\n")
        for d in reg["departments"]:
            print(f"  {d['number']:02d}. {d['name']:<34} ({len(d['roles']):2d} roles) -> {d['skill_path']}")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
