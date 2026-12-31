"""Paired Hindi & English animated Lord Krishna story generator (kids + adults).

Generates validated, retention-audited 9:16 animated story briefs using the
original procedural 3D `three_krishna` template plus life-lesson `quote_card`
and `outro_cta` scenes.

Usage:
  python -m factory.topics.krishna_stories --all
  python -m factory.topics.krishna_stories --episode govardhan --lang both
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from explainer.brief import Brief, check_channel, check_templates
from explainer.paths import ROOT

CHANNEL_BY_LANG = {
    "hi": {
        "channel": "krishna_katha_hi",
        "channel_name": "कृष्ण कथा हिंदी",
        "voice": "hi-IN-Chirp3-HD-Puck",
        "credit": "3D: मूल Three.js एनीमेशन",
        "cta_line": "हर रोज़ नई कृष्ण कथा और जीवन की सीख के लिए फॉलो करें",
        "cta_button": "SUBSCRIBE",
    },
    "en": {
        "channel": "krishna_tales_en",
        "channel_name": "Krishna Tales",
        "voice": "en-IN-Chirp3-HD-Puck",
        "credit": "3D: Original Three.js Animation",
        "cta_line": "Follow for animated Krishna stories & daily wisdom",
        "cta_button": "SUBSCRIBE",
    },
}

KRISHNA_THEME = {
    "style": "neon",
    "bg": "#0B102B",
    "primary": "#FFB703",
    "accent": "#00D4E0",
    "good": "#80ED99",
    "text": "#FFF8E7",
    "muted": "#B8C5E0",
    "grid": False,
    "fx": {
        "enabled": True,
        "three": False,
        "hook_punch": True,
        "intensity": 0.9,
    },
}


def _base_brief(
    *,
    brief_id: str,
    lang: str,
    title: str,
    title_variants: list[str],
    description: str,
    tags: list[str],
    sources: list[str],
    scenes: list[dict[str, Any]],
    bpm: int = 92,
    key: str = "G major",
    mood: str = "epic",
) -> dict[str, Any]:
    meta = CHANNEL_BY_LANG[lang]
    return {
        "id": brief_id,
        "channel": meta["channel"],
        "language": lang,
        "kind": "factual",
        "title": title,
        "title_variants": title_variants,
        "description": description,
        "strategy": "krishna_3d_story",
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
            "provider": "google",
            "voice": meta["voice"],
            "rate": "+6%",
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
        "theme": KRISHNA_THEME,
        "host": {"enabled": False},
        "captions": {
            "enabled": True,
            "max_chars": 20 if lang == "hi" else 22,
            "karaoke": True,
            "ost": True,
        },
        "scenes": scenes,
    }


def build_govardhan(lang: str) -> dict[str, Any]:
    """Episode 1: Lifting Govardhan Hill — Humility, Courage & Caring for Nature."""
    meta = CHANNEL_BY_LANG[lang]
    sources = [
        "https://www.britannica.com/topic/Krishna-Hindu-deity",
        "https://en.wikipedia.org/wiki/Govardhan_Hill",
        "https://en.wikipedia.org/wiki/Bhagavata_Purana",
    ]
    if lang == "hi":
        scenes = [
            {
                "name": "Hook",
                "template": "three_krishna",
                "seconds": 3.0,
                "ost": "एक उंगली पर पूरा पहाड़?",
                "voiceover": "सात साल के बच्चे ने एक छोटी उंगली पर पूरा पहाड़ क्यों उठाया?",
                "voice_override": {"rate": "+10%"},
                "cues": [{"id": "lift", "word": "पहाड़", "action": "impact", "sfx": "thud"}],
                "params": {
                    "pose": "govardhan",
                    "cam": {"from": [-24, 6, 6.2, 1.8], "to": [14, 10, 5.4, 1.9]},
                    "env": {"sky": ["#0D1538", "#2B3A67"], "clouds": True, "rain": True, "lightning": True, "vrindavan": True, "cast": ["villagers", "cows"]},
                    "big": "गोवर्धन लीला",
                    "credit": meta["credit"],
                },
            },
            {
                "name": "VrindavanPeace",
                "template": "three_krishna",
                "seconds": 4.8,
                "ost": "वृंदावन की सुबह",
                "voiceover": "श्रीमद्भागवत पुराण के अनुसार, वृंदावन के लोग हर साल देवराज इंद्र की पूजा करते थे।",
                "cues": [{"id": "flute_in", "word": "वृंदावन", "action": "glow", "sfx": "ding"}],
                "params": {
                    "pose": "flute",
                    "cam": {"from": [20, 8, 5.4, 1.35], "to": [-14, 10, 4.7, 1.45]},
                    "env": {"sky": ["#1B2A5E", "#F4A261"], "sun": [-4, 4.5, -16, 2.4], "vrindavan": True, "notes": True, "fireflies": True, "cast": ["villagers", "cows"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "KrishnaQuestion",
                "template": "three_krishna",
                "seconds": 5.0,
                "ost": "प्रकृति का सम्मान",
                "voiceover": "लेकिन छोटे कृष्ण ने पूछा — हमें तो गोवर्धन पर्वत और प्रकृति भोजन देते हैं, पहले उनका धन्यवाद क्यों नहीं?",
                "cues": [{"id": "ask", "word": "लेकिन", "action": "pulse", "sfx": "pop"}],
                "params": {
                    "pose": "teach",
                    "cam": {"from": [-18, 6, 4.8, 1.45], "to": [12, 8, 4.3, 1.5]},
                    "env": {"sky": ["#153B6B", "#76C7E8"], "clouds": True, "vrindavan": True, "petals": True, "cast": ["villagers"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "IndraStorm",
                "template": "three_krishna",
                "seconds": 4.8,
                "ost": "7 दिन का महातूफान!",
                "voiceover": "तभी अहंकार से क्रोधित इंद्र ने सात दिन तक भयानक तूफान और मूसलाधार बारिश भेज दी!",
                "cues": [{"id": "storm", "word": "तूफान", "action": "shake", "sfx": "whoosh"}],
                "params": {
                    "pose": "dance",
                    "cam": {"from": [28, 12, 5.8, 1.4], "to": [-22, 8, 5.0, 1.5]},
                    "env": {"sky": ["#080B1E", "#1F2A4D"], "clouds": True, "rain": True, "lightning": True, "vrindavan": True, "cast": ["villagers"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "MiracleLift",
                "template": "three_krishna",
                "seconds": 5.2,
                "ost": "कनिष्ठा पर गोवर्धन!",
                "voiceover": "फिर जो हुआ वह चमत्कार था — कृष्ण ने मुस्कुराते हुए पूरा गोवर्धन पर्वत अपनी छोटी उंगली पर उठा लिया!",
                "cues": [{"id": "miracle", "word": "चमत्कार", "action": "burst", "sfx": "ding"}],
                "params": {
                    "pose": "govardhan",
                    "cam": {"from": [18, 4, 5.8, 1.75], "to": [-18, 14, 5.2, 2.0]},
                    "env": {"sky": ["#0D1840", "#3D5A99"], "clouds": True, "rain": True, "lightning": True, "vrindavan": True, "halo": True, "cast": ["villagers", "cows"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "ShelterAndHumility",
                "template": "three_krishna",
                "seconds": 4.8,
                "ost": "अहंकार की हार",
                "voiceover": "पूरा गाँव सुरक्षित रहा। आखिरकार इंद्र का घमंड टूट गया और उन्होंने कृष्ण से क्षमा माँगी।",
                "cues": [{"id": "calm", "word": "सुरक्षित", "action": "glow", "sfx": "pop"}],
                "params": {
                    "pose": "bless",
                    "cam": {"from": [-15, 7, 5.0, 1.45], "to": [15, 9, 4.4, 1.55]},
                    "env": {"sky": ["#1A2250", "#FF9E6D"], "sun": [3, 4, -15, 2.2], "vrindavan": True, "petals": True, "halo": True, "diyas": True, "cast": ["villagers", "cows"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "LifeLesson",
                "template": "quote_card",
                "seconds": 5.2,
                "ost": "आज की सीख ✨",
                "voiceover": "बच्चों और बड़ों के लिए असली सीख — सच्ची ताकत घमंड में नहीं, प्रकृति और अपनों की रक्षा करने में है!",
                "cues": [{"id": "lesson", "word": "ताकत", "action": "highlight", "sfx": "ding"}],
                "params": {
                    "text": "सच्ची ताकत घमंड में नहीं, विनम्रता और प्रकृति की रक्षा में है।",
                    "highlight": ["सच्ची ताकत", "विनम्रता", "प्रकृति"],
                    "by": "— गोवर्धन लीला (श्रीमद्भागवत पुराण)",
                },
            },
            {
                "name": "OutroLoop",
                "template": "outro_cta",
                "seconds": 4.2,
                "ost": "अगली कथा किसकी?",
                "voiceover": "कमेंट में लिखें जय श्री कृष्ण — और जानिए क्यों एक छोटे से बच्चे ने उठाया पूरा पहाड़!",
                "cues": [{"id": "cta", "word": "कृष्ण", "action": "pop", "sfx": "pop"}],
                "params": {
                    "channel": meta["channel_name"],
                    "line": meta["cta_line"],
                    "button": meta["cta_button"],
                    "icon": "star",
                },
            },
        ]
        return _base_brief(
            brief_id="krishna-govardhan-hi",
            lang="hi",
            title="7 साल के कृष्ण ने एक उंगली पर पहाड़ क्यों उठाया? 🦚✨ #Shorts",
            title_variants=[
                "गोवर्धन लीला: अहंकार पर विनम्रता की जीत 🦚 #Shorts",
                "कृष्ण की यह कहानी हर बच्चे और बड़े को देखनी चाहिए ✨ #Shorts",
            ],
            description=(
                "जब वृंदावन पर सात दिन का महातूफान आया, तब बाल कृष्ण ने अपनी छोटी उंगली पर पूरा गोवर्धन पर्वत उठा लिया!\n"
                "बच्चों के लिए रोमांचक 3D एनिमेटेड कथा और बड़ों के लिए अहंकार व प्रकृति-रक्षा की गहरी सीख। (श्रीमद्भागवत पुराण की पारंपरिक कथा पर आधारित)\n\n"
                "3D दृश्य: मूल (Original) Three.js कोड द्वारा निर्मित। आवाज़: AI (Google Chirp 3 HD)।\n\n"
                "स्रोत:\n" + "\n".join(sources) + "\n\n"
                "#Krishna #Govardhan #KrishnaStories #HindiStories #MoralStories #Shorts"
            ),
            tags=["Krishna", "कृष्ण कथा", "Govardhan", "गोवर्धन लीला", "Hindi Moral Story", "Kids Story", "Bhagavata Purana", "3D Animation", "Shorts"],
            sources=sources,
            scenes=scenes,
            bpm=92,
            key="G major",
            mood="epic",
        )

    # English version
    scenes = [
        {
            "name": "Hook",
            "template": "three_krishna",
            "seconds": 3.0,
            "ost": "A Mountain on ONE Finger?",
            "voiceover": "Why did a 7-year-old boy lift an entire mountain on one little finger?",
            "voice_override": {"rate": "+10%"},
            "cues": [{"id": "lift", "word": "mountain", "action": "impact", "sfx": "thud"}],
            "params": {
                "pose": "govardhan",
                "cam": {"from": [-24, 6, 6.2, 1.8], "to": [14, 10, 5.4, 1.9]},
                "env": {"sky": ["#0D1538", "#2B3A67"], "clouds": True, "rain": True, "vrindavan": True},
                "big": "GOVARDHAN",
                "credit": meta["credit"],
            },
        },
        {
            "name": "VrindavanPeace",
            "template": "three_krishna",
            "seconds": 4.8,
            "ost": "Morning in Vrindavan",
            "voiceover": "In the Bhagavata Purana, the villagers of Vrindavan prayed every year to Indra, the proud king of rain.",
            "cues": [{"id": "flute_in", "word": "Vrindavan", "action": "glow", "sfx": "ding"}],
            "params": {
                "pose": "flute",
                "cam": {"from": [20, 8, 5.4, 1.35], "to": [-14, 10, 4.7, 1.45]},
                "env": {"sky": ["#1B2A5E", "#F4A261"], "sun": [-4, 4.5, -16, 2.4], "vrindavan": True, "notes": True, "fireflies": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "KrishnaQuestion",
            "template": "three_krishna",
            "seconds": 5.0,
            "ost": "Honor Nature First",
            "voiceover": "But young Krishna asked — Govardhan Hill gives us trees, water, and food. Why not thank nature instead?",
            "cues": [{"id": "ask", "word": "nature", "action": "pulse", "sfx": "pop"}],
            "params": {
                "pose": "teach",
                "cam": {"from": [-18, 6, 4.8, 1.45], "to": [12, 8, 4.3, 1.5]},
                "env": {"sky": ["#153B6B", "#76C7E8"], "clouds": True, "vrindavan": True, "petals": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "IndraStorm",
            "template": "three_krishna",
            "seconds": 4.8,
            "ost": "7 Days of Fury!",
            "voiceover": "Suddenly, furious with ego, Indra unleashed a terrifying storm of thunder and rain for seven nonstop days!",
            "cues": [{"id": "storm", "word": "storm", "action": "shake", "sfx": "whoosh"}],
            "params": {
                "pose": "dance",
                "cam": {"from": [28, 12, 5.8, 1.4], "to": [-22, 8, 5.0, 1.5]},
                "env": {"sky": ["#080B1E", "#1F2A4D"], "clouds": True, "rain": True, "vrindavan": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "MiracleLift",
            "template": "three_krishna",
            "seconds": 5.2,
            "ost": "The Giant Umbrella!",
            "voiceover": "Then came the miracle — Krishna smiled calmly and lifted all of Govardhan Hill on his tiny pinky finger!",
            "cues": [{"id": "miracle", "word": "miracle", "action": "burst", "sfx": "ding"}],
            "params": {
                "pose": "govardhan",
                "cam": {"from": [18, 4, 5.8, 1.75], "to": [-18, 14, 5.2, 2.0]},
                "env": {"sky": ["#0D1840", "#3D5A99"], "clouds": True, "rain": True, "vrindavan": True, "halo": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "ShelterAndHumility",
            "template": "three_krishna",
            "seconds": 4.8,
            "ost": "Ego Melts Away",
            "voiceover": "Every person and animal stayed safe beneath it. Indra's pride melted, and he bowed to Krishna in humility.",
            "cues": [{"id": "calm", "word": "humility", "action": "glow", "sfx": "pop"}],
            "params": {
                "pose": "bless",
                "cam": {"from": [-15, 7, 5.0, 1.45], "to": [15, 9, 4.4, 1.55]},
                "env": {"sky": ["#1A2250", "#FF9E6D"], "sun": [3, 4, -15, 2.2], "vrindavan": True, "petals": True, "halo": True, "diyas": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "LifeLesson",
            "template": "quote_card",
            "seconds": 5.2,
            "ost": "Today's Wisdom ✨",
            "voiceover": "The timeless lesson for kids and adults — true strength is never loud ego; it is calm courage that protects others.",
            "cues": [{"id": "lesson", "word": "strength", "action": "highlight", "sfx": "ding"}],
            "params": {
                "text": "True strength is never ego — it is calm courage, humility, and caring for nature.",
                "highlight": ["True strength", "courage", "humility"],
                "by": "— Govardhan Leela (Bhagavata Purana)",
            },
        },
        {
            "name": "OutroLoop",
            "template": "outro_cta",
            "seconds": 4.2,
            "ost": "Next Krishna Tale?",
            "voiceover": "Comment Jai Shri Krishna — and remember the secret behind how one small boy lifted a mountain!",
            "cues": [{"id": "cta", "word": "Krishna", "action": "pop", "sfx": "pop"}],
            "params": {
                "channel": meta["channel_name"],
                "line": meta["cta_line"],
                "button": meta["cta_button"],
                "icon": "star",
            },
        },
    ]
    return _base_brief(
        brief_id="krishna-govardhan-en",
        lang="en",
        title="Why a 7-Year-Old Lifted a Mountain on ONE Finger 🦚✨ #Shorts",
        title_variants=[
            "Govardhan Hill: Krishna's Timeless Lesson on Humility 🦚 #Shorts",
            "The Krishna Story Every Kid & Adult Should Know ✨ #Shorts",
        ],
        description=(
            "When a 7-day storm struck Vrindavan, young Krishna calmly lifted Govardhan Hill on his little finger!\n"
            "An original 3D animated story for kids and adults — blending wonder with timeless wisdom on humility and protecting nature. (Based on the Bhagavata Purana)\n\n"
            "3D Visuals: Original procedural Three.js animation. Voice: AI (Google Chirp 3 HD).\n\n"
            "Sources:\n" + "\n".join(sources) + "\n\n"
            "#Krishna #KrishnaStories #Govardhan #IndianMythology #MoralStories #Shorts"
        ),
        tags=["Krishna", "Krishna Stories", "Govardhan Hill", "Indian Mythology", "Kids Moral Story", "Bhagavata Purana", "3D Animation", "Shorts"],
        sources=sources,
        scenes=scenes,
        bpm=92,
        key="G major",
        mood="epic",
    )


def build_universe_mouth(lang: str) -> dict[str, Any]:
    """Episode 2: The Universe Inside Baby Krishna's Mouth — Wonder & Inner Greatness."""
    meta = CHANNEL_BY_LANG[lang]
    sources = [
        "https://www.britannica.com/topic/Krishna-Hindu-deity",
        "https://en.wikipedia.org/wiki/Yashoda",
        "https://en.wikipedia.org/wiki/Bhagavata_Purana",
    ]
    if lang == "hi":
        scenes = [
            {
                "name": "Hook",
                "template": "three_krishna",
                "seconds": 3.0,
                "ost": "मुँह में पूरा ब्रह्मांड?!",
                "voiceover": "माँ यशोदा ने बाल कृष्ण का मुँह खुलवाया — और अंदर जो देखा उसे देखकर वे दंग रह गईं!",
                "voice_override": {"rate": "+10%"},
                "cues": [{"id": "shock", "word": "दंग", "action": "impact", "sfx": "whoosh"}],
                "params": {
                    "pose": "bless",
                    "cam": {"from": [-14, 6, 5.0, 1.5], "to": [14, 10, 4.3, 1.6]},
                    "env": {"sky": ["#090826", "#2B1E6B"], "stars": True, "cosmos": True, "halo": True},
                    "big": "ब्रह्मांड दर्शन",
                    "credit": meta["credit"],
                },
            },
            {
                "name": "PlayfulBalKrishna",
                "template": "three_krishna",
                "seconds": 4.6,
                "ost": "नटखट बाल कृष्ण",
                "voiceover": "श्रीमद्भागवत पुराण के अनुसार, एक दिन गोकुल में छोटे कृष्ण माखन और मिट्टी के साथ खेल रहे थे।",
                "cues": [{"id": "play", "word": "माखन", "action": "pop", "sfx": "pop"}],
                "params": {
                    "pose": "makhan",
                    "cam": {"from": [18, 8, 4.9, 1.3], "to": [-14, 9, 4.4, 1.35]},
                    "env": {"sky": ["#1D356B", "#F6BD60"], "sun": [4, 5, -16, 2.2], "vrindavan": True, "fireflies": True, "cast": ["yashoda", "cows"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "Complaint",
                "template": "three_krishna",
                "seconds": 4.6,
                "ost": "मिट्टी खाई या नहीं?",
                "voiceover": "लेकिन दोस्तों ने माँ यशोदा से शिकायत कर दी — कान्हा ने मिट्टी खा ली है! कृष्ण बोले, मैंने नहीं खाई!",
                "cues": [{"id": "twist", "word": "लेकिन", "action": "pulse", "sfx": "pop"}],
                "params": {
                    "pose": "dance",
                    "cam": {"from": [-20, 9, 5.2, 1.35], "to": [15, 7, 4.6, 1.4]},
                    "env": {"sky": ["#153B6B", "#8ECAE6"], "clouds": True, "vrindavan": True, "petals": True},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "OpenMouth",
                "template": "three_krishna",
                "seconds": 4.8,
                "ost": "असली चमत्कार!",
                "voiceover": "माँ ने प्यार से कहा — चलो मुँह खोलकर दिखाओ। फिर जैसे ही कृष्ण ने मुँह खोला, चमत्कार हो गया!",
                "cues": [{"id": "open", "word": "चमत्कार", "action": "burst", "sfx": "ding"}],
                "params": {
                    "pose": "flute",
                    "cam": {"from": [16, 6, 5.0, 1.4], "to": [-10, 8, 4.0, 1.55]},
                    "env": {"sky": ["#121640", "#3F37C9"], "stars": True, "moon": [-3, 5, -15, 1.8], "yamuna": True, "notes": True},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "CosmicVision",
                "template": "three_krishna",
                "seconds": 5.2,
                "ost": "सूरज, चाँद और तारे ✨",
                "voiceover": "मिट्टी नहीं — अंदर चमकते सूरज, चाँद, करोड़ों तारे, नदियाँ, पहाड़ और खुद माँ यशोदा भी दिखाई दीं!",
                "cues": [{"id": "stars", "word": "तारे", "action": "glow", "sfx": "ding"}],
                "params": {
                    "pose": "bless",
                    "cam": {"from": [-22, 10, 5.4, 1.55], "to": [22, 6, 4.5, 1.65]},
                    "env": {"sky": ["#06051A", "#24145E"], "stars": True, "cosmos": True, "halo": True, "petals": True},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "MothersLove",
                "template": "three_krishna",
                "seconds": 4.6,
                "ost": "प्रेम सबसे बड़ा",
                "voiceover": "तब कृष्ण ने मुस्कुराकर माया हटा दी — ताकि माँ उन्हें भगवान नहीं, अपने प्यारे बेटे की तरह ही गले लगाएँ।",
                "cues": [{"id": "love", "word": "प्यारे", "action": "glow", "sfx": "pop"}],
                "params": {
                    "pose": "teach",
                    "cam": {"from": [14, 7, 4.8, 1.4], "to": [-14, 9, 4.3, 1.45]},
                    "env": {"sky": ["#1F1A48", "#FF9E6D"], "vrindavan": True, "diyas": True, "fireflies": True, "cast": ["yashoda"]},
                    "credit": meta["credit"],
                },
            },
            {
                "name": "LifeLesson",
                "template": "quote_card",
                "seconds": 5.2,
                "ost": "आज की सीख ✨",
                "voiceover": "असली सीख — किसी को छोटा समझकर कम मत आँको। हर इंसान के भीतर एक पूरा ब्रह्मांड छिपा है!",
                "cues": [{"id": "wisdom", "word": "ब्रह्मांड", "action": "highlight", "sfx": "ding"}],
                "params": {
                    "text": "किसी को छोटा मत समझो — हर बच्चे और हर इंसान के भीतर अनंत संभावनाओं का ब्रह्मांड है।",
                    "highlight": ["छोटा मत समझो", "अनंत संभावनाओं", "ब्रह्मांड"],
                    "by": "— ब्रह्मांड दर्शन (श्रीमद्भागवत पुराण)",
                },
            },
            {
                "name": "OutroLoop",
                "template": "outro_cta",
                "seconds": 4.2,
                "ost": "जय श्री कृष्ण 🦚",
                "voiceover": "यह कहानी परिवार के साथ शेयर करें — और याद रखें वह पल जब माँ यशोदा ने देखा पूरा ब्रह्मांड!",
                "cues": [{"id": "cta", "word": "शेयर", "action": "pop", "sfx": "pop"}],
                "params": {
                    "channel": meta["channel_name"],
                    "line": meta["cta_line"],
                    "button": meta["cta_button"],
                    "icon": "star",
                },
            },
        ]
        return _base_brief(
            brief_id="krishna-universe-mouth-hi",
            lang="hi",
            title="जब माँ यशोदा ने कृष्ण के मुँह में पूरा ब्रह्मांड देखा! 🌌🦚 #Shorts",
            title_variants=[
                "बाल कृष्ण की सबसे अद्भुत लीला — ब्रह्मांड दर्शन 🌌 #Shorts",
                "मिट्टी खाने की शिकायत और फिर हुआ सबसे बड़ा चमत्कार ✨ #Shorts",
            ],
            description=(
                "जब दोस्तों ने शिकायत की कि नन्हे कृष्ण ने मिट्टी खा ली है, तो माँ यशोदा ने उनका मुँह खुलवाया — और अंदर पूरा ब्रह्मांड चमक उठा!\n"
                "बच्चों और बड़ों दोनों के लिए एक खूबसूरत 3D एनिमेटेड कथा और जीवन की गहरी सीख। (श्रीमद्भागवत पुराण पर आधारित)\n\n"
                "3D दृश्य: मूल (Original) Three.js कोड द्वारा निर्मित। आवाज़: AI (Google Chirp 3 HD)।\n\n"
                "स्रोत:\n" + "\n".join(sources) + "\n\n"
                "#Krishna #Yashoda #BrahmandaDarshan #KrishnaStories #HindiStories #Shorts"
            ),
            tags=["Krishna", "Yashoda", "माँ यशोदा", "ब्रह्मांड दर्शन", "Bal Krishna", "Hindi Moral Story", "3D Animation", "Shorts"],
            sources=sources,
            scenes=scenes,
            bpm=88,
            key="C major",
            mood="calm",
        )

    # English version
    scenes = [
        {
            "name": "Hook",
            "template": "three_krishna",
            "seconds": 3.0,
            "ost": "A Universe Inside a Mouth?!",
            "voiceover": "Mother Yashoda asked baby Krishna to open his mouth — and what she saw inside left her speechless!",
            "voice_override": {"rate": "+10%"},
            "cues": [{"id": "shock", "word": "speechless", "action": "impact", "sfx": "whoosh"}],
            "params": {
                "pose": "bless",
                "cam": {"from": [-14, 6, 5.0, 1.5], "to": [14, 10, 4.3, 1.6]},
                "env": {"sky": ["#090826", "#2B1E6B"], "stars": True, "cosmos": True, "halo": True},
                "big": "THE COSMOS",
                "credit": meta["credit"],
            },
        },
        {
            "name": "PlayfulBalKrishna",
            "template": "three_krishna",
            "seconds": 4.6,
            "ost": "Playful Little Krishna",
            "voiceover": "According to the Bhagavata Purana, little Krishna loved playing with butter and clay in sunny Gokul.",
            "cues": [{"id": "play", "word": "butter", "action": "pop", "sfx": "pop"}],
            "params": {
                "pose": "makhan",
                "cam": {"from": [18, 8, 4.9, 1.3], "to": [-14, 9, 4.4, 1.35]},
                "env": {"sky": ["#1D356B", "#F6BD60"], "sun": [4, 5, -16, 2.2], "vrindavan": True, "fireflies": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "Complaint",
            "template": "three_krishna",
            "seconds": 4.6,
            "ost": "Did He Eat Clay?",
            "voiceover": "But his friends ran to Yashoda saying he ate dirt! Krishna shook his head with a mischievous smile.",
            "cues": [{"id": "twist", "word": "smile", "action": "pulse", "sfx": "pop"}],
            "params": {
                "pose": "dance",
                "cam": {"from": [-20, 9, 5.2, 1.35], "to": [15, 7, 4.6, 1.4]},
                "env": {"sky": ["#153B6B", "#8ECAE6"], "clouds": True, "vrindavan": True, "petals": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "OpenMouth",
            "template": "three_krishna",
            "seconds": 4.8,
            "ost": "Wait — Look Closer!",
            "voiceover": "Yashoda gently said, open wide and show me. Then, the moment little Krishna opened his mouth, everything changed!",
            "cues": [{"id": "open", "word": "changed", "action": "burst", "sfx": "ding"}],
            "params": {
                "pose": "flute",
                "cam": {"from": [16, 6, 5.0, 1.4], "to": [-10, 8, 4.0, 1.55]},
                "env": {"sky": ["#121640", "#3F37C9"], "stars": True, "moon": [-3, 5, -15, 1.8], "yamuna": True, "notes": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "CosmicVision",
            "template": "three_krishna",
            "seconds": 5.2,
            "ost": "Suns, Stars & Galaxies ✨",
            "voiceover": "No dirt — she saw swirling galaxies, suns, moons, oceans, mountains, and even herself holding little Krishna!",
            "cues": [{"id": "stars", "word": "galaxies", "action": "glow", "sfx": "ding"}],
            "params": {
                "pose": "bless",
                "cam": {"from": [-22, 10, 5.4, 1.55], "to": [22, 6, 4.5, 1.65]},
                "env": {"sky": ["#06051A", "#24145E"], "stars": True, "cosmos": True, "halo": True, "petals": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "MothersLove",
            "template": "three_krishna",
            "seconds": 4.6,
            "ost": "Love Over Awe",
            "voiceover": "Krishna softly closed his mouth so Yashoda could forget cosmic awe and simply hug her child with love.",
            "cues": [{"id": "love", "word": "love", "action": "glow", "sfx": "pop"}],
            "params": {
                "pose": "teach",
                "cam": {"from": [14, 7, 4.8, 1.4], "to": [-14, 9, 4.3, 1.45]},
                "env": {"sky": ["#1F1A48", "#FF9E6D"], "vrindavan": True, "diyas": True, "fireflies": True},
                "credit": meta["credit"],
            },
        },
        {
            "name": "LifeLesson",
            "template": "quote_card",
            "seconds": 5.2,
            "ost": "Today's Wisdom ✨",
            "voiceover": "The secret for kids and adults — never underestimate someone small. A whole universe of potential lives inside you!",
            "cues": [{"id": "wisdom", "word": "universe", "action": "highlight", "sfx": "ding"}],
            "params": {
                "text": "Never judge by small appearances — a whole universe of wonder lives inside every child and adult.",
                "highlight": ["small appearances", "universe of wonder"],
                "by": "— Brahmanda Darshan (Bhagavata Purana)",
            },
        },
        {
            "name": "OutroLoop",
            "template": "outro_cta",
            "seconds": 4.2,
            "ost": "Jai Shri Krishna 🦚",
            "voiceover": "Share this story with family — and remember the moment Yashoda looked inside baby Krishna's mouth!",
            "cues": [{"id": "cta", "word": "family", "action": "pop", "sfx": "pop"}],
            "params": {
                "channel": meta["channel_name"],
                "line": meta["cta_line"],
                "button": meta["cta_button"],
                "icon": "star",
            },
        },
    ]
    return _base_brief(
        brief_id="krishna-universe-mouth-en",
        lang="en",
        title="What Yashoda Saw Inside Baby Krishna's Mouth! 🌌🦚 #Shorts",
        title_variants=[
            "The Universe Inside Baby Krishna's Mouth | Animated Story 🌌 #Shorts",
            "Never Underestimate Anyone Small — Krishna's Wonder Story ✨ #Shorts",
        ],
        description=(
            "When friends complained that baby Krishna ate clay, Mother Yashoda asked him to open his mouth — and saw the entire cosmos shining inside!\n"
            "An original 3D animated story for kids and adults about wonder, love, and infinite inner potential. (Based on the Bhagavata Purana)\n\n"
            "3D Visuals: Original procedural Three.js animation. Voice: AI (Google Chirp 3 HD).\n\n"
            "Sources:\n" + "\n".join(sources) + "\n\n"
            "#Krishna #Yashoda #KrishnaStories #IndianMythology #KidsStories #Shorts"
        ),
        tags=["Krishna", "Yashoda", "Baby Krishna", "Brahmanda Darshan", "Krishna Stories", "Moral Stories", "3D Animation", "Shorts"],
        sources=sources,
        scenes=scenes,
        bpm=88,
        key="C major",
        mood="calm",
    )


EPISODES = {
    "govardhan": build_govardhan,
    "universe-mouth": build_universe_mouth,
}


def write_episode(episode: str, langs: tuple[str, ...] = ("hi", "en"), out_root: Path | None = None) -> list[Path]:
    builder = EPISODES[episode]
    root = out_root or (ROOT / "explainers")
    written: list[Path] = []
    for lang in langs:
        data = builder(lang)
        brief = Brief.model_validate(data)
        check_templates(brief)
        check_channel(brief)
        dst = root / brief.id / "brief.json"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(dst)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate paired Hindi & English Krishna animated story briefs.")
    ap.add_argument("--episode", choices=sorted(EPISODES), help="Single episode to generate")
    ap.add_argument("--all", action="store_true", help="Generate all episodes")
    ap.add_argument("--lang", choices=("hi", "en", "both"), default="both")
    args = ap.parse_args(argv)
    langs = ("hi", "en") if args.lang == "both" else (args.lang,)
    eps = sorted(EPISODES) if (args.all or not args.episode) else [args.episode]
    for ep in eps:
        for p in write_episode(ep, langs=langs):
            print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
