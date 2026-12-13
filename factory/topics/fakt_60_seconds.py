"""Pure-code 60-second Marathi Shorts generator for the `fakt_60_seconds` (@fakt60second) channel.

Targets strictly <= 60s (9:16, 1080x1920) with Google Cloud Chirp 3 HD (`mr-IN-Chirp3-HD-Charon`)
and passes `Brief.model_validate`, `check_channel`, `check_templates`, and `audit_brief` with 0 warnings.

Usage:
  python -m factory.topics.fakt_60_seconds
  python -m factory.topics.fakt_60_seconds --id fakt-60s-ai-agents --voice mr-IN-Chirp3-HD-Orus
"""
from __future__ import annotations

import argparse

from explainer.paths import ROOT
from factory.strategies import default_voice_config, make_brief, scene, write_brief

SOURCES = [
    "https://arxiv.org/abs/2210.03629",           # Yao et al. 2022 — ReAct: Synergizing Reasoning and Acting in Language Models
    "https://modelcontextprotocol.io/introduction",  # Model Context Protocol (MCP) for standardized LLM tool integration
]

TITLE_VARIANTS = [
    "ChatGPT फक्त बोलतो — पण AI Agents स्वतः काम कसं करतात? #Shorts",
    "६० सेकंदात AI Agents: ReAct Loop, Tools आणि MCP! #Shorts",
    "AI Agent म्हणजे काय? Chatbot पेक्षा वेगळा का असतो? #Shorts",
]


def build_ai_agents_60s_scenes() -> list[dict]:
    """6 crisp scenes (~47s planned, safely under 60s after TTS) explaining AI Agents in Marathi."""
    s1_hook = scene(
        "Hook",
        "hook_burst",
        "AI Agent वेगळा का?",
        "ChatGPT फक्त उत्तर देतो — पण AI Agent स्वतः टूल्स वापरून तुमचं काम पूर्ण करतो!",
        spoken_voiceover="चॅट-जीपीटी फक्त उत्तर देतो — पण एआय एजंट स्वतः टूल्स वापरून तुमचं काम पूर्ण करतो!",
        seconds=3.8,
        voice_override={"rate": "+10%"},
        cues=[{"id": "hook_agent", "word": "Agent", "occurrence": 1, "action": "burst", "sfx": "pop"}],
        params={
            "big": "AI Agent?",
            "sub": "बोलणारा नाही, काम करणारा AI!",
            "icons": ["robot", "tool", "brain", "bolt"],
            "host": {"mode": "off"},
        },
    )

    s2_react = scene(
        "ReActLoop",
        "cycle_loop",
        "ReAct लूप: विचार → कृती",
        "Agent आधी योजना आखतो, टूल चालवतो, निकाल तपासतो आणि काम संपेपर्यंत हे चक्र पुन्हा चालवतो.",
        spoken_voiceover="एजंट आधी योजना आखतो, टूल चालवतो, निकाल तपासतो आणि काम संपेपर्यंत हे चक्र पुन्हा चालवतो.",
        seconds=8.5,
        cues=[{"id": "loop_tool", "word": "टूल", "occurrence": 1, "action": "highlight", "sfx": "tick"}],
        params={
            "steps": ["विचार", "टूल कृती", "तपासणी", "सुधारणा"],
            "center": "ReAct",
            "center_icon": "robot",
            "laps": 1.5,
            "host": {"mode": "off"},
        },
    )

    s3_mcp = scene(
        "MCPToolArch",
        "system_arch",
        "मेंदू + MCP टूल्स + मेमरी",
        "LLM हा मेंदू असतो; MCP प्रोटोकॉलने तो ब्राउझर, कोड आणि डेटाबेसशी सुरक्षितपणे जोडला जातो.",
        spoken_voiceover="एलएलएम हा मेंदू असतो; एमसीपी प्रोटोकॉलने तो ब्राउझर, कोड आणि डेटाबेसशी सुरक्षितपणे जोडला जातो.",
        seconds=9.5,
        cues=[{"id": "mcp_hit", "word": "MCP", "occurrence": 1, "action": "highlight", "sfx": "pop"}],
        params={
            "load": "Agent Stack • Tool Calling",
            "nodes": [
                {"id": "goal", "icon": "user", "label": "तुमचं ध्येय", "sub": "Task Prompt", "role": "client"},
                {"id": "llm", "icon": "brain", "label": "LLM मेंदू", "sub": "Plan & Decide", "role": "compute", "cue": "mcp_hit"},
                {"id": "tools", "icon": "tool", "label": "MCP टूल्स", "sub": "API • Code • Web", "role": "db"},
            ],
            "branch": {"from": 1, "label": "VECTOR MEMORY", "hit": "Past Context", "cue": "mcp_hit"},
            "host": {"mode": "corner", "side": "left", "pose": "point"},
        },
    )

    s4_compare = scene(
        "ChatbotVsAgent",
        "compare_split",
        "Chatbot विरुद्ध AI Agent",
        "साधा Chatbot एकच उत्तर देऊन थांबतो; पण Agent स्वतः चुका सुधारत पायरी-पायरीने लक्ष्य गाठतो.",
        spoken_voiceover="साधा चॅटबॉट एकच उत्तर देऊन थांबतो; पण एजंट स्वतः चुका सुधारत पायरी-पायरीने लक्ष्य गाठतो.",
        seconds=9.5,
        cues=[{"id": "cmp_fix", "word": "सुधारत", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "vs": "VS",
            "left": {
                "title": "साधा Chatbot",
                "icon": "text",
                "good": False,
                "items": ["फक्त एकदा मजकूर उत्तर", "बाहेरची टूल्स चालवत नाही", "चूक स्वतः तपासत नाही"],
            },
            "right": {
                "title": "AI Agent",
                "icon": "robot",
                "good": True,
                "items": ["लूपमध्ये काम पूर्ण करतो", "MCP ने API व कोड चालवतो", "निकाल बघून स्वतः सुधारतो"],
            },
            "host": {"mode": "corner", "side": "right", "pose": "explain"},
        },
    )

    s5_cheatsheet = scene(
        "AgentCheatSheet",
        "cheat_sheet",
        "AI Agent ची ४ अंगं",
        "लक्षात ठेवा: LLM मेंदू, ReAct लूप, MCP टूल्स आणि Vector मेमरी — या चार गोष्टींनी खरा Agent बनतो!",
        spoken_voiceover="लक्षात ठेवा: एलएलएम मेंदू, रिॲक्ट लूप, एमसीपी टूल्स आणि व्हेक्टर मेमरी — या चार गोष्टींनी खरा एजंट बनतो!",
        seconds=9.5,
        cues=[{"id": "save_card", "word": "चार", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "title": "AI AGENT IN 60s",
            "badge": "SAVE 📌",
            "rows": [
                {"tag": "०१", "title": "LLM Brain", "detail": "योजना व निर्णय घेणारा मेंदू", "icon": "brain"},
                {"tag": "०२", "title": "ReAct Loop", "detail": "विचार → कृती → तपासणी चक्र", "icon": "gear"},
                {"tag": "०३", "title": "Tools & MCP", "detail": "कोड, सर्च व APIs शी जोडणी", "icon": "tool"},
                {"tag": "०४", "title": "Memory + Guard", "detail": "संदर्भ आठवण व सुरक्षित मर्यादा", "icon": "shield", "cue": "save_card"},
            ],
            "host": {"mode": "off"},
        },
    )

    s6_outro = scene(
        "Outro60s",
        "outro_cta",
        "फक्त ६० सेकंद!",
        "अशाच ६० सेकंदांच्या सोप्या मराठी टेक माहितीसाठी फक्त ६० सेकंद ला आत्ताच सबस्क्राईब करा!",
        spoken_voiceover="अशाच साठ सेकंदांच्या सोप्या मराठी टेक माहितीसाठी फक्त साठ सेकंद ला आत्ताच सबस्क्राईब करा!",
        seconds=4.0,
        cues=[{"id": "cta_sub", "word": "सबस्क्राईब", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "channel": "फक्त ६० सेकंद",
            "line": "६० सेकंदात AI आणि टेक्नॉलॉजी — सोप्या मराठीत",
            "button": "SUBSCRIBE",
            "icon": "clock",
            "host": {"mode": "off"},
        },
    )

    return [s1_hook, s2_react, s3_mcp, s4_compare, s5_cheatsheet, s6_outro]


def build_fakt_60s_brief(
    brief_id: str = "fakt-60s-ai-agents",
    *,
    voice_provider: str = "google",
    voice_name: str = "mr-IN-Chirp3-HD-Charon",
    style: str = "cartoon",
    platform: str = "both",
) -> dict:
    return make_brief(
        brief_id,
        channel="fakt_60_seconds",
        strategy="bytebytego_arch",
        style=style,
        platform=platform,
        aspect="9:16",
        title="AI Agents स्वतः काम कसं करतात? ६० सेकंदात! #Shorts",
        title_variants=TITLE_VARIANTS,
        description=(
            "साधा Chatbot आणि AI Agent मधला खरा फरक ६० सेकंदात: "
            "ReAct Loop, Tool Calling, MCP (Model Context Protocol) आणि Vector Memory — सोप्या मराठीत.\n\n"
            "#फक्त६०सेकंद #मराठी #AIAgents #MCP #AI #Marathi #Shorts"
        ),
        tags=["फक्त ६० सेकंद", "मराठी", "Marathi", "AI Agents", "MCP", "ReAct", "LLM", "Shorts"],
        sources=SOURCES,
        scenes=build_ai_agents_60s_scenes(),
        voice=default_voice_config(voice_provider, voice_name, strategy="bytebytego_arch"),
        pronunciation={
            "MCP": "एमसीपी",
            "ReAct": "रिॲक्ट",
            "Agent": "एजंट",
            "Chatbot": "चॅटबॉट",
        },
        max_seconds=60.0,
        rights_confirmed=True,
        synthetic_media_reviewed=True,
    )


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m factory.topics.fakt_60_seconds")
    p.add_argument("--id", default="fakt-60s-ai-agents")
    p.add_argument("--voice-provider", default="google", choices=["google", "sarvam", "edge"])
    p.add_argument("--voice", default="mr-IN-Chirp3-HD-Charon")
    p.add_argument("--style", default="cartoon", choices=["cartoon", "neon"])
    p.add_argument("--platform", default="both", choices=["both", "youtube", "instagram"])
    a = p.parse_args(argv)
    b = build_fakt_60s_brief(
        a.id,
        voice_provider=a.voice_provider,
        voice_name=a.voice,
        style=a.style,
        platform=a.platform,
    )
    out = write_brief(b)
    print(f"wrote {out.relative_to(ROOT)} ({len(b['scenes'])} scenes, channel={b['channel']}, voice={a.voice})")


if __name__ == "__main__":
    main()
