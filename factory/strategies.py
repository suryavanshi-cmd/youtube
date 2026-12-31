"""Pure-code multi-strategy video factory for YouTube Shorts, IG Reels, and explainers.

Encodes 5 proven viral technical content strategies in Python so briefs can be
generated, validated, and audited deterministically without manual JSON editing:
  - fireship_speedrun   : Paradox/crash hook -> bug_vs_fix -> code/flow -> algo_race -> loop
  - bytebytego_arch     : Scale hook -> system_arch -> bug_vs_fix -> compare_split -> cheat_sheet
  - branch_macro_micro  : Object hook -> macro_zoom -> mechanism -> memory_highway -> loop
  - veritasium_paradox  : Myth hook -> compare_split -> algo_race -> counter_stat -> curiosity CTA
  - ig_save_cheatsheet  : Mistake hook -> flow/arch -> compare_split -> cheat_sheet -> IG save CTA

Usage:
  python -m factory.strategies list
  python -m factory.strategies scaffold <id> --strategy bytebytego_arch --topic "..." --source https://...
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from explainer.brief import NEW_BRIEF_CAMERA, Brief, check_templates
from explainer.paths import ROOT

DEFAULT_PRONUNCIATION: dict[str, str] = {
    "AI": "एआय",
    "LLM": "एलएलएम",
    "LLMs": "एलएलएम्स",
    "CPU": "सीपीयू",
    "GPU": "जीपीयू",
    "VRAM": "व्ही-रॅम",
    "RAM": "रॅम",
    "SSD": "एसएसडी",
    "KV": "के-व्ही",
    "API": "एपीआय",
    "FP16": "एफपी सोळा",
    "INT4": "इंट चार",
    "BPE": "बीपीई",
    "GB": "जीबी",
    "TB": "टीबी",
    "TTFT": "टीटीएफटी",
    "ChatGPT": "चॅट-जीपीटी",
}


# Best Google Cloud Chirp 3 HD Marathi voices (mr-IN), matched by creator style/pacing.
GOOGLE_MARATHI_VOICES: dict[str, str] = {
    "mr-IN-Chirp3-HD-Charon": "Male: calm, deep, authoritative — tech, finance, educational explainers",
    "mr-IN-Chirp3-HD-Orus": "Male: crisp, clear, energetic — fast-paced YouTube narration & tutorials",
    "mr-IN-Chirp3-HD-Puck": "Male: warm, conversational, approachable — storytelling & casual walkthroughs",
    "mr-IN-Chirp3-HD-Aoede": "Female: smooth, articulate, expressive — best all-around female explainer narrator",
    "mr-IN-Chirp3-HD-Kore": "Female: steady, confident, neutral — structured tutorials & product demos",
    "mr-IN-Chirp3-HD-Leda": "Female: gentle, clear, engaging — step-by-step guides & educational content",
}

DEFAULT_VOICES_BY_PROVIDER: dict[str, str] = {
    "google": "mr-IN-Chirp3-HD-Charon",
    "edge": "mr-IN-ManoharNeural",
    "sarvam": "shubh",
}


@dataclass(frozen=True)
class StrategySpec:
    name: str
    goal: str
    style: str
    platform: str
    bpm: int
    mood: str
    key: str
    beat_templates: tuple[str, ...]
    hook_rate: str = "+10%"
    google_voice: str = "mr-IN-Chirp3-HD-Charon"


STRATEGIES: dict[str, StrategySpec] = {
    "hyper_retention_short": StrategySpec(
        name="hyper_retention_short",
        goal="Maximum-velocity factual Short: <=2.5s shock/curiosity hook, 3-5s fast cuts, open-loop bridges every 2nd scene, 3D FX punch, seamless loop.",
        style="cartoon",
        platform="both",
        bpm=124,
        mood="playful",
        key="G major",
        beat_templates=("hook_burst", "macro_zoom", "bug_vs_fix", "algo_race", "counter_stat", "cheat_sheet", "outro_cta"),
        hook_rate="+14%",
        google_voice="mr-IN-Chirp3-HD-Orus",
    ),
    "fireship_speedrun": StrategySpec(
        name="fireship_speedrun",
        goal="High-velocity dev retention: <=2.5s crash/paradox hook, bug->fix flip, live speed race, seamless loop.",
        style="cartoon",
        platform="both",
        bpm=124,
        mood="playful",
        key="G major",
        beat_templates=("hook_burst", "bug_vs_fix", "code_typing", "algo_race", "outro_cta"),
        hook_rate="+14%",
        google_voice="mr-IN-Chirp3-HD-Orus",
    ),
    "bytebytego_arch": StrategySpec(
        name="bytebytego_arch",
        goal="System design authority & IG Saves/DM Sends: clean color-coded architecture, cache bottleneck, cheat sheet.",
        style="cartoon",
        platform="both",
        bpm=118,
        mood="playful",
        key="G major",
        beat_templates=("hook_burst", "system_arch", "bug_vs_fix", "compare_split", "cheat_sheet", "outro_cta"),
        hook_rate="+12%",
        google_voice="mr-IN-Chirp3-HD-Charon",
    ),
    "branch_macro_micro": StrategySpec(
        name="branch_macro_micro",
        goal="Everyday object anchor -> continuous macro-to-micro zoom -> physical/memory bottleneck -> payoff.",
        style="cartoon",
        platform="youtube",
        bpm=116,
        mood="playful",
        key="G major",
        beat_templates=("hook_burst", "macro_zoom", "neural_net", "memory_highway", "outro_cta"),
        hook_rate="+12%",
        google_voice="mr-IN-Chirp3-HD-Orus",
    ),
    "veritasium_paradox": StrategySpec(
        name="veritasium_paradox",
        goal="Counter-intuitive myth opener -> proof comparison -> live simulation -> big number payoff.",
        style="cartoon",
        platform="youtube",
        bpm=114,
        mood="playful",
        key="C major",
        beat_templates=("hook_burst", "compare_split", "algo_race", "counter_stat", "outro_cta"),
        hook_rate="+12%",
        google_voice="mr-IN-Chirp3-HD-Charon",
    ),
    "ig_save_cheatsheet": StrategySpec(
        name="ig_save_cheatsheet",
        goal="Instagram Reels Sends-per-reach & Saves: 4:5 grid-safe OST, pipeline, speed diff, SAVE cheat sheet.",
        style="cartoon",
        platform="instagram",
        bpm=120,
        mood="playful",
        key="G major",
        beat_templates=("hook_burst", "system_arch", "algo_race", "cheat_sheet", "outro_cta"),
        hook_rate="+12%",
        google_voice="mr-IN-Chirp3-HD-Orus",
    ),
    "longform_documentary": StrategySpec(
        name="longform_documentary",
        goal="16:9 High-RPM Long-Form (8-15 min): 0-30s promise, home analogy, escalating 35s re-hooks, climax, bridge.",
        style="cartoon",
        platform="youtube",
        bpm=102,
        mood="calm",
        key="G major",
        beat_templates=("hook_burst", "macro_zoom", "system_arch", "bug_vs_fix", "algo_race", "compare_split", "counter_stat", "cheat_sheet", "outro_cta"),
        hook_rate="+6%",
        google_voice="mr-IN-Chirp3-HD-Charon",
    ),
}


def default_voice_config(
    provider: str = "google",
    voice_name: str | None = None,
    *,
    strategy: str = "bytebytego_arch",
    rate: str | None = None,
) -> dict[str, Any]:
    """Return a clean Voice config dict honoring strategy-tuned Chirp 3 HD defaults."""
    spec = STRATEGIES.get(strategy)
    resolved_voice = voice_name
    if not resolved_voice:
        if provider == "google" and spec is not None:
            resolved_voice = spec.google_voice
        else:
            resolved_voice = DEFAULT_VOICES_BY_PROVIDER.get(provider, "mr-IN-Chirp3-HD-Charon")
    is_long = strategy == "longform_documentary"
    resolved_rate = rate or (
        ("+2%" if provider == "google" else "+5%")
        if is_long
        else ("+8%" if provider == "google" else "+10%")
    )
    return {
        "provider": provider,
        "voice": resolved_voice,
        "rate": resolved_rate,
        "pitch": "+0Hz",
        "lead": 0.15 if is_long else (0.06 if strategy == "hyper_retention_short" else 0.08),
        "tail": 0.35 if is_long else (0.16 if strategy == "hyper_retention_short" else 0.18),
    }


def estimate_seconds(voiceover: str, min_s: float = 2.4, max_s: float = 18.0) -> float:
    words = max(1, len(voiceover.split()))
    return round(min(max_s, max(min_s, words / 2.7 + 0.5)), 1)


def scene(
    name: str,
    template: str,
    ost: str,
    voiceover: str,
    params: dict[str, Any] | None = None,
    *,
    spoken_voiceover: str | None = None,
    seconds: float | None = None,
    voice_override: dict[str, Any] | None = None,
    cues: list[dict[str, Any]] | None = None,
    cam: list[list[float]] | None = None,
    engine: str = "html",
) -> dict[str, Any]:
    """Build one validated scene dictionary with optional camera keyframes and word-synced cues."""
    p = dict(params or {})
    if cam is not None:
        p["cam"] = cam
    sc: dict[str, Any] = {
        "name": name,
        "engine": engine,
        "template": template,
        "seconds": seconds if seconds is not None else estimate_seconds(voiceover),
        "ost": ost,
        "voiceover": voiceover,
        "params": p,
    }
    if spoken_voiceover:
        sc["spoken_voiceover"] = spoken_voiceover
    if voice_override:
        sc["voice_override"] = voice_override
    if cues:
        sc["cues"] = cues
    return sc


def make_brief(
    brief_id: str,
    *,
    strategy: str,
    title: str,
    description: str,
    sources: list[str],
    scenes: list[dict[str, Any]],
    channel: str = "marathi_sense",
    language: str = "mr",
    kind: str = "factual",
    title_variants: list[str] | None = None,
    tags: list[str] | None = None,
    style: str | None = None,
    platform: str | None = None,
    voice: dict[str, Any] | None = None,
    music: dict[str, Any] | None = None,
    pronunciation: dict[str, str] | None = None,
    host: dict[str, Any] | None = None,
    max_seconds: float | None = None,
    aspect: str = "9:16",
    rights_confirmed: bool = False,
    synthetic_media_reviewed: bool = False,
    made_for_kids: bool = False,
) -> dict[str, Any]:
    """Assemble a complete v2 brief dict using a registered viral strategy preset."""
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy '{strategy}'; choose from {sorted(STRATEGIES)}")
    spec = STRATEGIES[strategy]
    wide = aspect == "16:9" or (strategy == "longform_documentary" and aspect != "9:16")
    W, H = (1920, 1080) if wide else (1080, 1920)
    resolved_max = max_seconds if max_seconds is not None else (900.0 if wide else 120.0)
    # Marathi Sense enforces clean white-paper cartoon theme (#FFFFFF) by default.
    st = "cartoon" if channel == "marathi_sense" and style is None else (style or spec.style)
    fx_cfg = {"enabled": True, "three": True, "hook_punch": True, "intensity": 1.15 if strategy == "hyper_retention_short" else 1.0}
    theme = (
        {"style": "cartoon", "bg": "#FFFFFF", "ink": "#1D1D24", "primary": "#2F6BFF", "accent": "#FF7A1A", "good": "#1FAA59", "text": "#1D1D24", "muted": "#6B6F80", "grid": False, "fx": fx_cfg}
        if st == "cartoon"
        else {"style": "neon", "bg": "#05070D", "primary": "#00D4FF", "accent": "#FF6B00", "good": "#3DFFA2", "text": "#F4F6FB", "muted": "#7C8BA6", "grid": True, "fx": fx_cfg}
    )
    if st == "cartoon" and not wide:
        theme["camera"] = dict(NEW_BRIEF_CAMERA)  # bigger, zoomed-in visuals for new portrait videos
    merged_pron = dict(DEFAULT_PRONUNCIATION)
    if pronunciation:
        merged_pron.update(pronunciation)
    brief: dict[str, Any] = {
        "id": brief_id,
        "channel": channel,
        "language": language,
        "kind": kind,
        "strategy": strategy,
        "platform": platform or spec.platform,
        "title": title,
        "title_variants": title_variants or [],
        "description": description,
        "tags": tags or ["मराठी", "Marathi", "Tech", "AI", "Shorts"],
        "sources": sources,
        "rights_confirmed": rights_confirmed,
        "made_for_kids": made_for_kids,
        "synthetic_media_reviewed": synthetic_media_reviewed,
        "format": {"width": W, "height": H, "fps": 30, "max_seconds": resolved_max},
        "voice": voice or default_voice_config("google", strategy=strategy),
        "pronunciation": merged_pron,
        "music": music or {"source": "procedural", "bpm": spec.bpm, "key": spec.key, "mood": spec.mood, "volume": 0.24},
        "theme": theme,
        "host": host or {"enabled": False},
        "captions": {"enabled": True, "max_chars": 26 if wide else 20, "karaoke": True, "ost": True},
        "scenes": scenes,
    }
    return brief


def write_brief(brief_data: dict[str, Any], out_dir: Path | None = None) -> Path:
    """Validate against Brief schema + template registry and write brief.json."""
    parsed = Brief.model_validate(brief_data)
    check_templates(parsed)
    target_dir = out_dir or (ROOT / "explainers" / parsed.id)
    target_dir.mkdir(parents=True, exist_ok=True)
    p = target_dir / "brief.json"
    p.write_text(json.dumps(brief_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def scaffold_strategy(
    brief_id: str,
    *,
    strategy: str,
    topic: str,
    sources: list[str],
    aspect: str | None = None,
    voice_provider: str = "google",
    voice_name: str | None = None,
    rights_confirmed: bool = True,
    synthetic_media_reviewed: bool = True,
) -> dict[str, Any]:
    """Generate a ready-to-customize Marathi strategy brief purely in Python."""
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy '{strategy}'; choose from {sorted(STRATEGIES)}")
    spec = STRATEGIES[strategy]
    sample_params: dict[str, tuple[str, str, dict[str, Any]]] = {
        "hook_burst": ("९९% चूक करतात!", f"{topic} — आत नेमकं काय होतं?", {"big": "?", "sub": topic, "icons": ["chip", "bolt", "brain", "code"]}),
        "bug_vs_fix": ("अडचण आणि उपाय", "जुनी पद्धत अडकते — पण नवीन युक्ती वेग दसपटीने वाढवते.", {
            "bad": {"title": "जुनी पद्धत", "code": "for x in all: recompute(x)", "stat": "SLOW"},
            "good": {"title": "नवीन युक्ती", "code": "cache.lookup(x)  # O(1)", "stat": "FAST"},
        }),
        "system_arch": ("सिस्टमचा नकाशा", "रिक्वेस्ट सर्व्हरकडे जाते, कॅशेमधून उत्तर मिळालं तर काम क्षणात होतं.", {
            "load": "10k req/s",
            "nodes": [
                {"id": "u", "icon": "phone", "label": "युजर", "role": "client"},
                {"id": "api", "icon": "network", "label": "सर्व्हर", "role": "gateway"},
                {"id": "db", "icon": "database", "label": "डेटाबेस", "role": "db"},
            ],
            "branch": {"from": 1, "label": "CACHE", "hit": "HIT"},
        }),
        "code_typing": ("कोडमध्ये बघा", "फक्त तीन ओळींचा कोड पूर्ण काम झटपट करून दाखवतो.", {
            "title": "demo.py", "lines": ["data = load()", "ans = cache.get(data)", "print(ans)"], "output": "OK",
        }),
        "algo_race": ("वेगाची शर्यत", "दोन्ही पद्धती एकाच वेळी धावल्या तर फरक स्वतः बघा.", {
            "slow": {"title": "साधी पद्धत", "sub": "O(n²)"},
            "fast": {"title": "स्मार्ट पद्धत", "sub": "O(n)"},
            "tokens": 16,
            "badge": "प्रचंड वेग!",
        }),
        "macro_zoom": ("आत डोकावूया", "बाहेरून सोपं दिसणारं काम आत किती वेगाने चालतं बघा.", {
            "layers": [{"label": "ॲप", "sub": "Input", "icon": "phone"}, {"label": "चिप", "sub": "Compute", "icon": "chip"}, {"label": "निकाल", "sub": "Output", "icon": "bolt"}],
        }),
        "neural_net": ("आतलं गणित", "अब्जावधी वजनं एकत्र गुणाकार करून अचूक पॅटर्न शोधतात.", {"layers": [3, 4, 4, 2]}),
        "memory_highway": ("डेटाचा महामार्ग", "खरा वेग प्रोसेसरपेक्षा मेमरीचा रस्ता किती रुंद आहे यावर ठरतो.", {
            "top": {"label": "साधा रस्ता", "value": "Low", "lanes": 2},
            "bottom": {"label": "वेगवान रस्ता", "value": "High", "lanes": 8},
        }),
        "compare_split": ("तुलना", "जुनी आणि नवी पद्धत समोरासमोर ठेवल्यावर चित्र स्पष्ट होतं.", {
            "left": {"title": "पूर्वी", "items": ["हळू", "जास्त खर्च"], "good": False},
            "right": {"title": "आता", "items": ["वेगवान", "बचत"], "good": True},
        }),
        "counter_stat": ("खरा आकडा", "या एका बदलामुळे वेळ आणि खर्च दोन्ही मोठ्या प्रमाणात वाचतात.", {"value": 10, "suffix": "×", "label": "वेगाचा फरक", "sub": topic}),
        "cheat_sheet": ("चीट शीट — सेव्ह करा", "सगळं एका नजरेत — लक्षात ठेवायला ही यादी सेव्ह करा!", {
            "title": topic,
            "badge": "SAVE 📌",
            "rows": [
                {"tag": "०१", "title": "समस्या", "detail": "वेळ व मेमरी", "icon": "clock"},
                {"tag": "०२", "title": "उपाय", "detail": "कॅशे + बॅचिंग", "icon": "bolt"},
            ],
        }),
        "outro_cta": ("मराठी सेन्स", "आणि म्हणूनच ही युक्ती सगळ्यांत महत्त्वाची ठरते — फॉलो करा!", {"channel": "मराठी सेन्स", "line": "सेव्ह आणि फॉलो करा", "icon": "bulb"}),
    }
    scenes = []
    for idx, tpl in enumerate(spec.beat_templates):
        ost, vo, params = sample_params[tpl]
        kwargs: dict[str, Any] = {}
        if idx == 0:
            kwargs["seconds"] = 3.5
            kwargs["voice_override"] = {"rate": spec.hook_rate}
        scenes.append(scene(f"Beat{idx + 1}_{tpl}", tpl, ost, vo, params, **kwargs))

    resolved_aspect = aspect or ("16:9" if strategy == "longform_documentary" else "9:16")
    is_long = resolved_aspect == "16:9"
    suffix = "" if is_long else " #Shorts"
    return make_brief(
        brief_id,
        strategy=strategy,
        aspect=resolved_aspect,
        title=f"{topic} — आत नेमकं काय होतं?{suffix}"[:100],
        title_variants=[
            f"९९% लोक {topic} चुकीचं समजतात!{suffix}"[:100],
            f"{topic} १० पट वेगवान कसं होतं?{suffix}"[:100],
        ],
        description=f"{topic} सोप्या मराठीत — {spec.goal}\n\n#मराठी #Tech #AI #Marathi" + ("" if is_long else " #Shorts"),
        sources=sources,
        scenes=scenes,
        voice=default_voice_config(voice_provider, voice_name, strategy=strategy),
        rights_confirmed=rights_confirmed,
        synthetic_media_reviewed=synthetic_media_reviewed,
    )


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m factory.strategies")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sc = sub.add_parser("scaffold")
    sc.add_argument("id")
    sc.add_argument("--strategy", required=True, choices=sorted(STRATEGIES))
    sc.add_argument("--topic", required=True)
    sc.add_argument("--source", action="append", required=True)
    sc.add_argument("--aspect", choices=["9:16", "16:9"], default=None)
    sc.add_argument("--voice-provider", choices=["google", "sarvam", "edge"], default="google")
    sc.add_argument("--voice", default=None)
    a = p.parse_args(argv)
    if a.cmd == "list":
        for k, s in STRATEGIES.items():
            print(f"{k:22s} [{s.style}/{s.platform}] {' -> '.join(s.beat_templates)}")
        return
    b = scaffold_strategy(
        a.id,
        strategy=a.strategy,
        topic=a.topic,
        sources=a.source,
        aspect=a.aspect,
        voice_provider=a.voice_provider,
        voice_name=a.voice,
    )
    out = write_brief(b)
    print(f"wrote {out.relative_to(ROOT)} ({len(b['scenes'])} scenes, strategy={a.strategy})")


if __name__ == "__main__":
    main()
