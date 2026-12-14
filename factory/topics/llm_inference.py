"""Code-only generator for the Marathi LLM & Inference explainer topic.

Combines the deep-research viral techniques across 5 selectable strategies
(or the default `hybrid_viral` cut mixing ByteByteGo, Fireship, Branch
Education, 3Blue1Brown, and Instagram Saves):

  python -m factory.topics.llm_inference                 # writes explainers/llm-inference-marathi/brief.json
  python -m factory.topics.llm_inference --strategy fireship_speedrun --id llm-fireship
"""
from __future__ import annotations

import argparse
from pathlib import Path

from explainer.paths import ROOT
from factory.strategies import default_voice_config, make_brief, scene, write_brief

SOURCES = [
    "https://arxiv.org/abs/1706.03762",
    "https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them",
    "https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/",
    "https://arxiv.org/abs/2309.06180",
    "https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/",
]

COMMON_TITLE_VARIANTS = [
    "९९% लोक चुकतात: ChatGPT एक शब्द असा लिहितो! #Shorts",
    "KV Cache नसेल तर ChatGPT अडकतो का? #Shorts",
    "एका शब्दामागे गिगाबाइट्स डेटा! LLM Inference #Shorts",
]


def build_scenes(strategy: str = "bytebytego_arch") -> list[dict]:
    """Assemble scenes purely in Python with cues, camera pan/zoom, and spoken phonetics."""
    hook = scene(
        "Hook",
        "hook_burst",
        "१ शब्द = अख्खा डेटा?",
        "ChatGPT विचार करत नाही — तो फक्त पुढचा शब्द मोजतो!",
        spoken_voiceover="चॅट-जीपीटी विचार करत नाही — तो फक्त पुढचा शब्द मोजतो!",
        seconds=3.8,
        voice_override={"rate": "+12%"},
        cues=[{"id": "hook_word", "word": "पुढचा", "occurrence": 1, "action": "burst", "sfx": "pop"}],
        params={"big": "1 शब्द", "sub": "LLM आत काय करतो?", "icons": ["brain", "chip", "code", "bolt"], "host": {"mode": "off"}},
    )
    zoom = scene(
        "MacroZoom",
        "macro_zoom",
        "फोन ते एक टोकन",
        "तुमचा मेसेज फोनमधून क्लाऊड GPU रॅककडे जातो, तिथे ट्रान्सफॉर्मर फक्त एक टोकन मोजतो.",
        spoken_voiceover="तुमचा मेसेज फोनमधून क्लाऊड जीपीयू रॅककडे जातो, तिथे ट्रान्सफॉर्मर फक्त एक टोकन मोजतो.",
        cues=[{"id": "zoom_chip", "word": "GPU", "occurrence": 1, "action": "zoom", "sfx": "whoosh"}],
        params={
            "layers": [
                {"label": "फोन चॅट", "sub": "Prompt", "icon": "phone"},
                {"label": "GPU सर्व्हर", "sub": "Cloud Cluster", "icon": "cloud"},
                {"label": "ट्रान्सफॉर्मर", "sub": "Billions Params", "icon": "chip"},
                {"label": "पुढचा टोकन", "sub": "Probability", "icon": "bolt"},
            ],
        },
    )
    tokens = scene(
        "TokensAttention",
        "tokens_attention",
        "Tokens → Attention",
        "आधी वाक्य टोकन्समध्ये तुटतं. मग Attention शब्दांचा संबंध बघून पुढचा शब्द निवडतो.",
        spoken_voiceover="आधी वाक्य टोकन्समध्ये तुटतं. मग अटेन्शन शब्दांचा संबंध बघून पुढचा शब्द निवडतो.",
        cues=[
            {"id": "attention", "word": "Attention", "occurrence": 1, "action": "highlight", "sfx": "pop"},
            {"id": "next", "word": "पुढचा", "occurrence": 1, "action": "success", "sfx": "ding"},
        ],
        cam=[[0.0, 0.48, 0.48, 1.0], [0.55, 0.47, 0.62, 1.07], [0.92, 0.5, 0.5, 1.0]],
        params={
            "tokens": ["राजा", "सिंहासनावर", "जाऊन", "शांत"],
            "focus": 0,
            "next": [
                {"tok": "बसला", "p": 0.78},
                {"tok": "गेला", "p": 0.14},
                {"tok": "पळाला", "p": 0.03},
            ],
        },
    )
    arch = scene(
        "PrefillDecode",
        "system_arch",
        "Prefill vs Decode",
        "पहिल्या टप्प्यात Prefill अख्खा प्रॉम्प्ट वाचतो; नंतर Decode एक-एक शब्द लूपमध्ये तयार करतो.",
        spoken_voiceover="पहिल्या टप्प्यात प्री-फिल अख्खा प्रॉम्प्ट वाचतो — नंतर डिकोड एक-एक शब्द लूपमध्ये तयार करतो.",
        cues=[
            {"id": "prefill", "word": "Prefill", "occurrence": 1, "action": "highlight", "sfx": "tick"},
            {"id": "cache", "word": "तयार", "occurrence": 1, "action": "highlight", "sfx": "pop"},
        ],
        params={
            "load": "2 Phases: Prefill → Decode",
            "nodes": [
                {"id": "u", "icon": "phone", "label": "Prompt (Input)", "sub": "तुमचा प्रश्न", "role": "client"},
                {"id": "pf", "icon": "bolt", "label": "1. Prefill Phase", "sub": "Parallel Compute (TTFT)", "role": "gateway", "cue": "prefill"},
                {"id": "dc", "icon": "gear", "label": "2. Decode Loop", "sub": "1 Token / Step (Memory-Bound)", "role": "compute", "cue": "cache"},
            ],
            "branch": {"from": 2, "label": "KV CACHE", "hit": "O(n) REUSE", "cue": "cache"},
        },
    )
    kv_fix = scene(
        "KVCacheFix",
        "bug_vs_fix",
        "KV Cache नसता तर?",
        "कॅशे नसेल तर प्रत्येक शब्दासाठी जुनं सगळं पुन्हा मोजावं लागतं; KV Cache ते वाचवतो!",
        spoken_voiceover="कॅशे नसेल तर प्रत्येक शब्दासाठी जुनं सगळं पुन्हा मोजावं लागतं — के-व्ही कॅशे ते वाचवतो!",
        cues=[
            {"id": "slow", "word": "पुन्हा", "occurrence": 1, "action": "error", "sfx": "buzz"},
            {"id": "fix", "word": "KV", "occurrence": 1, "action": "success", "sfx": "ding"},
        ],
        params={
            "bad": {"title": "Cache शिवाय क्रॅश", "code": "for t in tokens: recompute_all()", "stat": "O(n²) • प्रचंड धीमा"},
            "good": {"title": "KV Cache युक्ती", "code": "k, v = kv_cache.reuse()  # VRAM", "stat": "O(n) • झटपट वेग"},
            "fix_cue": "fix",
        },
    )
    race = scene(
        "LiveRace",
        "algo_race",
        "वेगाची खरी शर्यत",
        "पहा: कॅशे शिवाय वेग अडकतो, पण KV Cache सोबत शब्द न थांबता वाहतात!",
        spoken_voiceover="पहा: कॅशे शिवाय वेग अडकतो — पण के-व्ही कॅशे सोबत शब्द न थांबता वाहतात!",
        cues=[{"id": "win", "word": "वाहतात!", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "slow": {"title": "No KV Cache", "sub": "O(n²)"},
            "fast": {"title": "With KV Cache", "sub": "O(n)"},
            "tokens": 18,
            "badge": "अखंड वेग!",
        },
    )
    highway = scene(
        "BandwidthBottleneck",
        "memory_highway",
        "असली अडथळा = मेमरी!",
        "खरा वेग मेमरी बँडविड्थवर ठरतो — कारण एका शब्दासाठी अख्खे वजनं VRAM मधून आणावे लागतात!",
        spoken_voiceover="खरा वेग मेमरी बँडविड्थवर ठरतो — कारण एका शब्दासाठी अख्खे वजनं व्ही-रॅम मधून आणावे लागतात!",
        voice_override={"rate": "+0%"},
        cues=[{"id": "vram", "word": "VRAM", "occurrence": 1, "action": "zoom", "sfx": "whoosh"}],
        params={
            "top": {"label": "साधी रॅम (DDR5)", "value": "~90 GB/s", "lanes": 2},
            "bottom": {"label": "AI GPU HBM", "value": "3,350+ GB/s", "lanes": 10},
            "note": "मेमरी रस्ता रुंद = वेग जास्त!",
        },
    )
    quant = scene(
        "Quantization",
        "compare_split",
        "FP16 → INT4 (४× बचत)",
        "आणि Quantization वजनं १६ बिटवरून ४ बिटवर आणतं — म्हणजे मेमरी थेट चार पट कमी!",
        spoken_voiceover="आणि क्वांटायझेशन वजनं सोळा बिटवरून चार बिटवर आणतं — म्हणजे मेमरी थेट चार पट कमी!",
        cues=[{"id": "four_x", "word": "चार", "occurrence": 1, "action": "burst", "sfx": "pop"}],
        params={
            "left": {"title": "FP16 (16-bit)", "icon": "database", "items": ["70B ≈ 140 GB", "मोठे सर्व्हर GPU", "जास्त खर्च"], "good": False},
            "right": {"title": "INT4 (4-bit)", "icon": "bolt", "items": ["70B ≈ 35 GB (४× कमी)", "लहान GPU वर चालतो", "तेज डि-कोडिंग"], "good": True},
            "vs": "४×",
        },
    )
    sheet = scene(
        "CheatSheet",
        "cheat_sheet",
        "LLM चीट शीट — सेव्ह करा",
        "चार शब्द लक्षात ठेवा: Tokens, Prefill, KV Cache आणि INT4 — ही यादी आत्ताच सेव्ह करा!",
        spoken_voiceover="चार शब्द लक्षात ठेवा: टोकन्स, प्री-फिल, के-व्ही कॅशे आणि इंट चार — ही यादी आत्ताच सेव्ह करा!",
        cues=[{"id": "save", "word": "सेव्ह", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "title": "LLM INFERENCE",
            "badge": "SAVE & SHARE 📌",
            "rows": [
                {"tag": "TOKENS", "title": "शब्दांचे तुकडे", "detail": "~0.75 words/token (EN)", "icon": "text"},
                {"tag": "PREFILL", "title": "संपूर्ण Prompt वाचन", "detail": "Parallel Compute (TTFT)", "icon": "bolt"},
                {"tag": "KV CACHE", "title": "जुना डेटा साठवा", "detail": "O(n²) → O(n) Decode", "icon": "database"},
                {"tag": "INT4", "title": "४× कमी VRAM", "detail": "Bandwidth = खरी गती", "icon": "chip"},
            ],
        },
    )
    outro = scene(
        "OutroLoop",
        "outro_cta",
        "० आणि १ → पुढचा शब्द!",
        "आणि म्हणूनच फक्त पुढचा एक शब्द शोधायला इतका वेगवान खेळ चालतो — फॉलो करा!",
        spoken_voiceover="आणि म्हणूनच फक्त पुढचा एक शब्द शोधायला इतका वेगवान खेळ चालतो — फॉलो करा!",
        seconds=3.8,
        params={"channel": "मराठी सेन्स", "line": "अशाच टेक व्हिडिओसाठी सेव्ह व फॉलो करा", "icon": "bulb", "host": {"mode": "off"}},
    )

    if strategy == "fireship_speedrun":
        return [hook, kv_fix, tokens, race, quant, outro]
    if strategy == "branch_macro_micro":
        return [hook, zoom, tokens, arch, highway, sheet, outro]
    if strategy == "veritasium_paradox":
        return [hook, tokens, kv_fix, race, quant, outro]
    if strategy == "ig_save_cheatsheet":
        return [hook, arch, kv_fix, race, sheet, outro]
    if strategy == "longform_documentary":
        long_outro = scene(
            "OutroBridge",
            "outro_cta",
            "पुढचा भाग नक्की बघा!",
            "आता तुम्हाला एक शब्द कसा तयार होतो ते समजलं — सबस्क्राईब करा आणि पुढचा व्हिडिओ पहा!",
            spoken_voiceover="आता तुम्हाला एक शब्द कसा तयार होतो ते समजलं — सबस्क्राईब करा आणि पुढचा व्हिडिओ पहा!",
            seconds=4.5,
            params={"channel": "मराठी सेन्स", "line": "पूर्ण सिस्टीम डिझाइन आणि AI व्हिडिओ सिरीज", "icon": "bulb", "host": {"mode": "off"}},
        )
        return [hook, zoom, tokens, arch, kv_fix, race, highway, quant, sheet, long_outro]
    # Default: full multi-technique hybrid (bytebytego_arch / all-in-one showcase)
    return [hook, zoom, tokens, arch, kv_fix, race, highway, quant, sheet, outro]


def build_llm_inference_brief(
    brief_id: str = "llm-inference-marathi",
    *,
    strategy: str = "bytebytego_arch",
    style: str = "cartoon",
    platform: str | None = None,
    aspect: str | None = None,
    voice_provider: str = "google",
    voice_name: str | None = None,
) -> dict:
    wide = (aspect == "16:9") or (strategy == "longform_documentary" and aspect != "9:16")
    resolved_aspect = "16:9" if wide else "9:16"
    resolved_platform = platform or ("youtube" if wide else "both")
    suffix = "" if wide else " #Shorts"
    variants = [t.replace(" #Shorts", "") for t in COMMON_TITLE_VARIANTS] if wide else COMMON_TITLE_VARIANTS
    tags = ["मराठी", "Marathi", "LLM", "Inference", "KV Cache", "AI", "ChatGPT"] + ([] if wide else ["Shorts"])
    return make_brief(
        brief_id,
        strategy=strategy,
        style=style,
        platform=resolved_platform,
        aspect=resolved_aspect,
        title=f"ChatGPT एका शब्दासाठी काय करतो? — LLM आतून{suffix}",
        title_variants=variants,
        description=(
            "ChatGPT किंवा कोणताही LLM उत्तर देताना आत नेमकं काय होतं? "
            "Tokens, Attention, Prefill vs Decode, KV Cache (O(n²) ते O(n)), "
            "Memory Bandwidth आणि INT4 Quantization — सोप्या मराठीत.\n\n"
            + ("#मराठी #LLM #AI #ChatGPT #Marathi" if wide else "#मराठी #LLM #AI #ChatGPT #Marathi #Shorts")
        ),
        tags=tags,
        sources=SOURCES,
        scenes=build_scenes(strategy),
        voice=default_voice_config(voice_provider, voice_name, strategy=strategy),
        max_seconds=900.0 if wide else 120.0,
        rights_confirmed=True,
        synthetic_media_reviewed=True,
    )


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m factory.topics.llm_inference")
    p.add_argument("--id", default="llm-inference-marathi")
    p.add_argument("--strategy", default="bytebytego_arch")
    p.add_argument("--style", default="cartoon", choices=["cartoon", "neon"])
    p.add_argument("--platform", default=None, choices=["both", "youtube", "instagram"])
    p.add_argument("--aspect", default=None, choices=["9:16", "16:9"])
    p.add_argument("--voice-provider", default="google", choices=["google", "sarvam", "edge"])
    p.add_argument("--voice", default=None)
    a = p.parse_args(argv)
    b = build_llm_inference_brief(
        a.id,
        strategy=a.strategy,
        style=a.style,
        platform=a.platform,
        aspect=a.aspect,
        voice_provider=a.voice_provider,
        voice_name=a.voice,
    )
    out = write_brief(b)
    print(f"wrote {out.relative_to(ROOT)} ({len(b['scenes'])} scenes, strategy={a.strategy})")


if __name__ == "__main__":
    main()
