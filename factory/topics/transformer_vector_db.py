"""Code-only detailed Marathi generator: Transformers, Vector DB (RAG/HNSW), Attention, FFNN, and KV Cache.

Default voice is Google Cloud Chirp 3 HD (`mr-IN-Chirp3-HD-Charon`) in 16:9 widescreen
(`longform_documentary`) so dense architecture, matrix, and vector-space diagrams
render clearly; `--aspect 9:16` switches cleanly to a vertical Shorts/Reels layout.

Usage:
  python -m factory.topics.transformer_vector_db
  python -m factory.topics.transformer_vector_db --aspect 9:16 --id transformer-vector-db-shorts
"""
from __future__ import annotations

import argparse
from pathlib import Path

from explainer.paths import ROOT
from factory.strategies import default_voice_config, make_brief, scene, write_brief

SOURCES = [
    "https://arxiv.org/abs/1706.03762",   # Vaswani et al. 2017 — Transformer, Multi-Head Attention, Positional Encoding, FFNN (d_model=512, d_ff=2048, 8 heads)
    "https://arxiv.org/abs/2005.11401",   # Lewis et al. 2020 — Retrieval-Augmented Generation (RAG)
    "https://arxiv.org/abs/1603.09320",   # Malkov & Yashunin 2016 — HNSW Approximate Nearest Neighbor Search
    "https://arxiv.org/abs/2012.14913",   # Geva et al. 2021 — Transformer Feed-Forward Layers Are Key-Value Memories (~2/3 parameters)
]

TITLE_VARIANTS = [
    "ChatGPT आतून कसं विचार करतो? Transformer + Vector DB + FFNN",
    "Vector DB, Self-Attention आणि FFNN — AI ची संपूर्ण मेमरी यंत्रणा",
    "प्रत्येक शब्दामागे Q·K·V आणि 4× FFNN! सखोल मराठी विश्लेषण",
]


def _pick_host(wide: bool, *, mode: str, side: str, pose: str, say: str = "") -> dict:
    cfg: dict = {"mode": mode, "side": side, "pose": pose}
    if say and wide:
        cfg["say"] = say
    return cfg


def build_scenes(*, aspect: str = "16:9") -> list[dict]:
    """Assemble 16 detailed, non-overlapping scenes covering Embeddings -> Vector DB -> Attention -> FFNN -> Decode."""
    wide = aspect == "16:9"

    s01_hook = scene(
        "Hook",
        "hook_burst",
        "Transformer आत काय?",
        "ChatGPT प्रश्नांची उत्तरं देत नाही — आत Vector DB, Attention आणि FFNN ची वेगवान साखळी धावते!",
        spoken_voiceover="चॅट-जीपीटी प्रश्नांची उत्तरं देत नाही — आत व्हेक्टर डीबी, अटेन्शन आणि एफ-एफ-एन-एन ची वेगवान साखळी धावते!",
        seconds=4.0,
        voice_override={"rate": "+8%"},
        cues=[{"id": "hook_attn", "word": "Attention", "occurrence": 1, "action": "burst", "sfx": "pop"}],
        params={
            "big": "Transformer?",
            "sub": "Vector DB • Attention • FFNN",
            "icons": ["database", "brain", "network", "bolt"],
            "host": {"mode": "off"},
        },
    )

    s02_zoom = scene(
        "PipelineZoom",
        "macro_zoom",
        "संपूर्ण AI पाइपलाइन",
        "तुमचा प्रश्न आधी Vector DB मधून संदर्भ आणतो आणि मग Transformer च्या Attention आणि FFNN थरांमधून पुढचा शब्द घडवतो.",
        spoken_voiceover="तुमचा प्रश्न आधी व्हेक्टर डीबी मधून संदर्भ आणतो आणि मग ट्रान्सफॉर्मर च्या अटेन्शन आणि एफ-एफ-एन-एन थरांमधून पुढचा शब्द घडवतो.",
        cues=[{"id": "zoom_vdb", "word": "Vector", "occurrence": 1, "action": "zoom", "sfx": "whoosh"}],
        params={
            "layers": [
                {"label": "१. टोकन व एम्बेडिंग", "sub": "Text → Vectors", "icon": "text"},
                {"label": "२. Vector DB (RAG)", "sub": "External Long-Term Memory", "icon": "database"},
                {"label": "३. Self-Attention", "sub": "Q · Kᵀ Context Linking", "icon": "network"},
                {"label": "४. FFNN + Softmax", "sub": "4× MLP Knowledge → Token", "icon": "brain"},
            ],
            "host": _pick_host(wide, mode="half", side="left", pose="explain", say="४ टप्प्यांचं संपूर्ण इंजिन!"),
        },
    )

    s03_embeddings = scene(
        "WordEmbeddings",
        "word_map",
        "शब्दांचा नकाशा: Embeddings",
        "संगणक अक्षरं समजत नाही; प्रत्येक टोकन शेकडो संख्यांच्या Vector मध्ये बदलून अर्थाच्या नकाशावर बसवला जातो.",
        spoken_voiceover="संगणक अक्षरं समजत नाही; प्रत्येक टोकन शेकडो संख्यांच्या व्हेक्टर मध्ये बदलून अर्थाच्या नकाशावर बसवला जातो.",
        cam=[[0.0, 0.5, 0.5, 1.0], [0.5, 0.44, 0.44, 1.06], [0.92, 0.5, 0.5, 1.0]],
        cues=[{"id": "vec_map", "word": "Vector", "occurrence": 1, "action": "highlight", "sfx": "pop"}],
        params={
            "groups": ["राजेशाही", "शहरं"],
            "words": [
                {"w": "पुरुष", "x": 0.18, "y": 0.28, "g": 0},
                {"w": "राजा", "x": 0.36, "y": 0.22, "g": 0},
                {"w": "स्त्री", "x": 0.20, "y": 0.58, "g": 0},
                {"w": "राणी", "x": 0.38, "y": 0.52, "g": 0},
                {"w": "मुंबई", "x": 0.72, "y": 0.32, "g": 1},
                {"w": "दिल्ली", "x": 0.80, "y": 0.54, "g": 1},
            ],
            "arrows": [["पुरुष", "राजा"], ["स्त्री", "राणी"]],
            "note": "समान अर्थ = नकाशावर जवळचे Vectors!",
            "host": _pick_host(wide, mode="corner", side="left", pose="point"),
        },
    )

    s04_keyword_vs_vdb = scene(
        "KeywordVsVectorDB",
        "bug_vs_fix",
        "साधा सर्च का अडकतो?",
        "साधा Keyword Search शब्द न जुळल्यास अपयशी ठरतो; पण Vector DB दोन वाक्यांमधला अर्थ आणि कोन मोजून अचूक संदर्भ शोधतो.",
        spoken_voiceover="साधा की-वर्ड सर्च शब्द न जुळल्यास अपयशी ठरतो; पण व्हेक्टर डीबी दोन वाक्यांमधला अर्थ आणि कोन मोजून अचूक संदर्भ शोधतो.",
        cues=[{"id": "fix_vdb", "word": "Vector", "occurrence": 1, "action": "pop", "sfx": "ding"}],
        params={
            "bad": {
                "title": "Keyword SQL Search",
                "code": "WHERE text LIKE '%प्रोसेसर गरम%'",
                "stat": "0 RESULTS ('CPU heat' चुकला!)",
            },
            "good": {
                "title": "Vector DB (Cosine Sim)",
                "code": "cos(query_vec, doc_vec) = 0.94",
                "stat": "अचूक अर्थ लगेच सापडला!",
            },
            "fix_cue": "fix_vdb",
            "host": _pick_host(wide, mode="corner", side="right", pose="point"),
        },
    )

    s05_vdb_rag = scene(
        "VectorDBArchitecture",
        "system_arch",
        "Vector DB व HNSW (RAG)",
        "Vector DB कोट्यवधी Vectors मध्ये शोधण्यासाठी HNSW हा बहुस्तरीय ग्राफ वापरतो — त्यामुळे RAG ताज्या फाईल्स आणून देतो.",
        spoken_voiceover="व्हेक्टर डीबी कोट्यवधी व्हेक्टर्स मध्ये शोधण्यासाठी एच-एन-एस-डब्ल्यू हा बहुस्तरीय ग्राफ वापरतो — त्यामुळे रॅग ताज्या फाईल्स आणून देतो.",
        cues=[
            {"id": "hnsw_hit", "word": "HNSW", "occurrence": 1, "action": "highlight", "sfx": "pop"},
            {"id": "rag_go", "word": "RAG", "occurrence": 1, "action": "success", "sfx": "ding"},
        ],
        params={
            "load": "RAG Pipeline • O(log N) Retrieval",
            "nodes": [
                {"id": "q", "icon": "phone", "label": "Prompt", "sub": "User Query", "role": "client"},
                {"id": "emb", "icon": "code", "label": "Embedder", "sub": "Dense Vector", "role": "gateway"},
                {"id": "idx", "icon": "database", "label": "Vector DB", "sub": "HNSW Graph", "role": "compute", "cue": "hnsw_hit"},
                {"id": "llm", "icon": "brain", "label": "Transformer", "sub": "RAG Context", "role": "db", "cue": "rag_go"},
            ],
            "branch": {"from": 2, "label": "COSINE + HNSW", "hit": "Top-5 Docs", "cue": "hnsw_hit"},
            "host": _pick_host(wide, mode="corner", side="left", pose="explain"),
        },
    )

    s06_hnsw_race = scene(
        "HNSWSearchRace",
        "algo_race",
        "Linear Scan vs HNSW वेग",
        "लाखो Vectors एकेक तपासण्यापेक्षा HNSW ग्राफ महामार्गाच्या शॉर्टकटप्रमाणे काही मिलिसेकंदात नेमका पत्ता गाठतो.",
        spoken_voiceover="लाखो व्हेक्टर्स एकेक तपासण्यापेक्षा एच-एन-एस-डब्ल्यू ग्राफ महामार्गाच्या शॉर्टकटप्रमाणे काही मिलिसेकंदात नेमका पत्ता गाठतो.",
        cues=[{"id": "hnsw_fast", "word": "मिलिसेकंदात", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "slow": {"title": "Flat Brute-Force Scan", "sub": "O(N) 10M vectors"},
            "fast": {"title": "HNSW Graph Index", "sub": "O(log N) Multi-Layer"},
            "tokens": 20,
            "badge": "प्रचंड वेगवान संदर्भ शोध!",
            "host": _pick_host(wide, mode="corner", side="left", pose="wow"),
        },
    )

    s07_positional = scene(
        "PositionalEntry",
        "flow_chain",
        "शब्दांचा क्रम: Positional Encoding",
        "Transformer सगळे शब्द एकाच वेळी वाचतो; म्हणून Positional Encoding प्रत्येक वेक्टरवर त्या शब्दाच्या जागेचा अनोखा ठसा उमटवतो.",
        spoken_voiceover="ट्रान्सफॉर्मर सगळे शब्द एकाच वेळी वाचतो; म्हणून पोझिशनल एन्कोडिंग प्रत्येक व्हेक्टरवर त्या शब्दाच्या जागेचा अनोखा ठसा उमटवतो.",
        cues=[{"id": "pos_tag", "word": "Positional", "occurrence": 1, "action": "highlight", "sfx": "tick"}],
        params={
            "direction": "horizontal" if wide else "vertical",
            "nodes": [
                {"icon": "text", "label": "Tokens + RAG"},
                {"icon": "chip", "label": "Token Vector"},
                {"icon": "clock", "label": "Position Wave", "cue": "pos_tag"},
                {"icon": "network", "label": "Ordered Input"},
            ],
            "host": {"mode": "off"},
        },
    )

    s08_qkv = scene(
        "AttentionQKV",
        "list_reveal",
        "Attention चे ३ स्तंभ: Q, K, V",
        "Self-Attention मध्ये प्रत्येक टोकन तीन रूपांत येतो: Query विचारते, Key ओळख सांगते आणि Value योग्य माहिती पुढे देते.",
        spoken_voiceover="सेल्फ अटेन्शन मध्ये प्रत्येक टोकन तीन रूपांत येतो: क्वेरी विचारते, की ओळख सांगते आणि व्हॅल्यू योग्य माहिती पुढे देते.",
        cues=[
            {"id": "q_cue", "word": "Query", "occurrence": 1, "action": "highlight", "sfx": "pop"},
            {"id": "v_cue", "word": "Value", "occurrence": 1, "action": "success", "sfx": "tick"},
        ],
        params={
            "title": "Q · K · V = संदर्भ जोडणी",
            "points": [
                "Query (Q): 'मला कोणत्या शब्दांचा संदर्भ हवा?'",
                "Key (K): 'माझ्याकडे कोणती ओळख व विषय आहे?'",
                "Value (V): 'जुळल्यास मला कोणता अर्थ द्यायचा?'",
            ],
            "icons": ["search", "lock", "bulb"],
            "host": _pick_host(wide, mode="corner", side="left", pose="explain"),
        },
    )

    s09_qk_matrix = scene(
        "AttentionDotMatrix",
        "matrix_multiply",
        "Q × Kᵀ आणि GPU Tensor Cores",
        "प्रत्येक शब्दाची Query इतर सगळ्या Keys सोबत गुणाकार करते; आधुनिक GPU वर ही प्रचंड मॅट्रिक्स एका झटक्यात सुटते.",
        spoken_voiceover="प्रत्येक शब्दाची क्वेरी इतर सगळ्या कीज सोबत गुणाकार करते; आधुनिक जीपीयू वर ही प्रचंड मॅट्रिक्स एका झटक्यात सुटते.",
        cues=[{"id": "qk_dot", "word": "Query", "occurrence": 1, "action": "highlight", "sfx": "pop"}],
        params={
            "phase": "tensor",
            "note": "Attention(Q,K,V) = softmax(Q·Kᵀ / √d_k) · V",
            "host": _pick_host(wide, mode="corner", side="left", pose="point"),
        },
    )

    s10_multihead_arcs = scene(
        "MultiHeadAttention",
        "tokens_attention",
        "Multi-Head Self-Attention",
        "उदाहरणात 'राजा' आणि 'सिंहासनावर' यांच्यात मजबूत Attention जोडणी होते — असे ८ समांतर Heads एकाच वेळी संदर्भ वाचतात.",
        spoken_voiceover="उदाहरणात 'राजा' आणि 'सिंहासनावर' यांच्यात मजबूत अटेन्शन जोडणी होते — असे आठ समांतर हेड्स एकाच वेळी संदर्भ वाचतात.",
        cues=[
            {"id": "attention", "word": "Attention", "occurrence": 1, "action": "highlight", "sfx": "pop"},
            {"id": "next", "word": "वाचतात", "occurrence": 1, "action": "success", "sfx": "ding"},
        ],
        params={
            "tokens": ["राजा", "सिंहासनावर", "शांतपणे", "जाऊन"],
            "focus": 0,
            "next": [
                {"tok": "बसला", "p": 0.78},
                {"tok": "बोलला", "p": 0.14},
                {"tok": "निघाला", "p": 0.05},
            ],
            "host": {"mode": "off"},
        },
    )

    s11_ffnn_expand = scene(
        "FFNNArchitecture",
        "neural_net",
        "FFNN: जिथे ज्ञान साठवलेलं असतं",
        "Attention ने संदर्भ जोडल्यावर प्रत्येक टोकन स्वतंत्रपणे FFNN मधून जातो — इथे आकार चौपट होऊन मॉडेलचं ज्ञान जागं होतं.",
        spoken_voiceover="अटेन्शन ने संदर्भ जोडल्यावर प्रत्येक टोकन स्वतंत्रपणे एफ-एफ-एन-एन मधून जातो — इथे आकार चौपट होऊन मॉडेलचं ज्ञान जागं होतं.",
        cues=[{"id": "ffnn_fire", "word": "FFNN", "occurrence": 1, "action": "highlight", "sfx": "pop"}],
        params={
            "layers": [3, 6, 3],
            "inputs": ["d=512", "Attn", "x"],
            "outputs": ["4× d_ff", "2048", "Fact Out"],
            "backprop": False,
            "loss": False,
            "host": {"mode": "off"},
        },
    )

    s12_attn_vs_ffnn = scene(
        "AttentionVsFFNN",
        "compare_split",
        "Attention विरुद्ध FFNN भूमिका",
        "Attention शब्दांमधला संवाद घडवतो, तर एकूण पॅरामीटर्सपैकी सुमारे दोन-तृतीयांश भाग FFNN मध्ये Key-Value स्मृती जपतो.",
        spoken_voiceover="अटेन्शन शब्दांमधला संवाद घडवतो, तर एकूण पॅरामीटर्सपैकी सुमारे दोन-तृतीयांश भाग एफ-एफ-एन-एन मध्ये की-व्हॅल्यू स्मृती जपतो.",
        cues=[{"id": "ffnn_kv", "word": "FFNN", "occurrence": 1, "action": "highlight", "sfx": "tick"}],
        params={
            "vs": "+",
            "left": {
                "title": "Self-Attention",
                "icon": "network",
                "good": True,
                "color": "#2F6BFF",
                "items": [
                    "शब्दांत संवाद (Token ↔ Token)",
                    "Q, K, V ने संदर्भ जोडणी",
                    "वाक्यात कोण कोणाबद्दल ते ओळखतं",
                ],
            },
            "right": {
                "title": "FFNN (MLP Layer)",
                "icon": "brain",
                "good": True,
                "color": "#FF7A1A",
                "items": [
                    "प्रत्येक टोकनवर स्वतंत्र विचार",
                    "५१२ → २०४८ चौपट विस्तार",
                    "~२/३ वजने Key-Value स्मृती जपतात",
                ],
            },
            "host": _pick_host(wide, mode="corner", side="right", pose="point"),
        },
    )

    s13_residual_neuron = scene(
        "ResidualAndFFNNNeuron",
        "neuron_math",
        "Residual बायपास व FFNN न्यूरॉन",
        "प्रत्येक ब्लॉकमध्ये Residual बायपास मूळ अर्थ जपतो, तर LayerNorm आणि FFNN न्यूरॉन योग्य तथ्य सिग्नल पुढे पाठवतात.",
        spoken_voiceover="प्रत्येक ब्लॉकमध्ये रेसिड्युअल बायपास मूळ अर्थ जपतो, तर लेअर-नॉर्म आणि एफ-एफ-एन-एन न्यूरॉन योग्य तथ्य सिग्नल पुढे पाठवतात.",
        cues=[{"id": "res_bypass", "word": "Residual", "occurrence": 1, "action": "highlight", "sfx": "pop"}],
        params={
            "inputs": [
                {"label": "संदर्भ (Q·K)", "x": 0.9, "w": 2.0},
                {"label": "FFNN Key", "x": 0.8, "w": 1.6},
                {"label": "Residual x", "x": 0.7, "w": 1.0},
            ],
            "bias": -1.0,
            "question": "अचूक तथ्य सक्रिय?",
            "yes": "होय (Pass)",
            "no": "थांबवा",
            "host": _pick_host(wide, mode="corner", side="left", pose="explain"),
        },
    )

    s14_three_memories = scene(
        "ThreeTierMemory",
        "memory_shelves",
        "AI चे ३ मेमरी थर एकत्र",
        "KV Cache चालू संवादाचा वेग सांभाळतो, FFNN जुनं प्रशिक्षण ज्ञान जपतो, आणि Vector DB ताज्या माहितीचं गोडाऊन जोडतो.",
        spoken_voiceover="के-व्ही कॅशे चालू संवादाचा वेग सांभाळतो, एफ-एफ-एन-एन जुनं प्रशिक्षण ज्ञान जपतो, आणि व्हेक्टर डीबी ताज्या माहितीचं गोडाऊन जोडतो.",
        cues=[
            {"id": "tier_kv", "word": "KV", "occurrence": 1, "action": "highlight", "sfx": "pop"},
            {"id": "tier_vdb", "word": "Vector", "occurrence": 1, "action": "success", "sfx": "ding"},
        ],
        params={
            "items": [
                {"name": "KV Cache (Attention)", "what": "चालू संवादाचे जुने Keys व Values (O(n))", "time": "क्षणात", "icon": "bolt"},
                {"name": "FFNN (MLP Weights)", "what": "ट्रेनिंगमधील पॅरामेट्रिक स्मृती (~२/३ भाग)", "time": "स्थिर", "icon": "brain"},
                {"name": "Vector DB (RAG)", "what": "कधीही अपडेट होणारं बाह्य गोडाऊन", "time": "HNSW", "icon": "database"},
            ],
            "host": _pick_host(wide, mode="corner", side="left", pose="point"),
        },
    )

    s15_cheatsheet = scene(
        "TransformerCheatSheet",
        "cheat_sheet",
        "संपूर्ण Transformer चीट शीट",
        "थोडक्यात: Embeddings, Vector DB, Positional Order, Q-K-V Attention आणि FFNN हे सगळे मिलिसेकंदात एक-एक शब्द घडवतात.",
        spoken_voiceover="थोडक्यात: एम्बेडिंग्ज, व्हेक्टर डीबी, पोझिशनल ऑर्डर, क्वेरी-की-व्हॅल्यू अटेन्शन आणि एफ-एफ-एन-एन हे सगळे मिलिसेकंदात एक-एक शब्द घडवतात.",
        cues=[{"id": "cs_done", "word": "मिलिसेकंदात", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "title": "TRANSFORMER + VECTOR DB + FFNN",
            "badge": "SAVE & REWATCH 📌",
            "rows": [
                {"tag": "०१", "title": "Embeddings + Vector DB", "detail": "अर्थ Vectors → HNSW व RAG ने ताजा संदर्भ", "icon": "database"},
                {"tag": "०२", "title": "Positional + Residual Norm", "detail": "शब्दांचा क्रम + सिग्नल स्थिर ठेवणारा बायपास", "icon": "clock"},
                {"tag": "०३", "title": "Multi-Head Attention", "detail": "softmax(Q·Kᵀ / √d) · V ने शब्दांत जोडणी", "icon": "network"},
                {"tag": "०४", "title": "FFNN (4× MLP) + KV Cache", "detail": "५१२→२०४८ ज्ञान शोध → Softmax ने पुढचा टोकन", "icon": "brain", "cue": "cs_done"},
            ],
            "host": _pick_host(wide, mode="corner", side="right", pose="thumbs"),
        },
    )

    s16_outro = scene(
        "OutroSubscribe",
        "outro_cta",
        "पुढचा भाग नक्की पहा!",
        "आता Vector DB पासून FFNN पर्यंत Transformer चं अख्खं इंजिन स्पष्ट झालं — अशाच सखोल मराठी टेक व्हिडिओसाठी सबस्क्राईब करा!",
        spoken_voiceover="आता व्हेक्टर डीबी पासून एफ-एफ-एन-एन पर्यंत ट्रान्सफॉर्मर चं अख्खं इंजिन स्पष्ट झालं — अशाच सखोल मराठी टेक व्हिडिओसाठी सबस्क्राईब करा!",
        seconds=4.5,
        cues=[{"id": "cta_sub", "word": "सबस्क्राईब", "occurrence": 1, "action": "success", "sfx": "ding"}],
        params={
            "channel": "मराठी सेन्स",
            "line": "Transformers, Vector DB, Systems & Hardware — सखोल मराठीत",
            "button": "SUBSCRIBE",
            "icon": "bulb",
            "host": {"mode": "off"},
        },
    )

    return [
        s01_hook,
        s02_zoom,
        s03_embeddings,
        s04_keyword_vs_vdb,
        s05_vdb_rag,
        s06_hnsw_race,
        s07_positional,
        s08_qkv,
        s09_qk_matrix,
        s10_multihead_arcs,
        s11_ffnn_expand,
        s12_attn_vs_ffnn,
        s13_residual_neuron,
        s14_three_memories,
        s15_cheatsheet,
        s16_outro,
    ]


def build_transformer_brief(
    brief_id: str = "transformer-vector-db-marathi",
    *,
    aspect: str = "16:9",
    voice_provider: str = "google",
    voice_name: str = "mr-IN-Chirp3-HD-Charon",
    style: str = "cartoon",
    platform: str | None = None,
) -> dict:
    wide = aspect == "16:9"
    strategy = "longform_documentary" if wide else "bytebytego_arch"
    resolved_platform = platform or ("youtube" if wide else "both")
    title = (
        "Transformer, Vector DB, Attention आणि FFNN — आत नेमकं काय घडतं?"
        if wide
        else "Transformer, Vector DB आणि FFNN आतून कसं चालतं? #Shorts"
    )
    variants = TITLE_VARIANTS if wide else [f"{t[:88]} #Shorts" for t in TITLE_VARIANTS]
    tags = [
        "मराठी", "Marathi", "Transformer", "Vector DB", "Self-Attention",
        "FFNN", "MLP", "RAG", "HNSW", "KV Cache", "AI", "LLM",
    ] + ([] if wide else ["Shorts"])

    return make_brief(
        brief_id,
        strategy=strategy,
        style=style,
        platform=resolved_platform,
        aspect=aspect,
        title=title,
        title_variants=variants,
        description=(
            "Transformer आर्किटेक्चरचं सखोल मराठी स्पष्टीकरण: "
            "Tokenization, Word Embeddings, Vector DB (Cosine Similarity, HNSW, RAG), "
            "Positional Encoding, Multi-Head Self-Attention (Q, K, V व Matrix Multiply), "
            "Residual + LayerNorm, FFNN (MLP 4× विस्तार व Key-Value Memory), KV Cache आणि Softmax Decode.\n\n"
            + ("#मराठी #Transformer #VectorDB #Attention #FFNN #AI #Marathi"
               if wide else "#मराठी #Transformer #VectorDB #Attention #FFNN #AI #Shorts")
        ),
        tags=tags,
        sources=SOURCES,
        scenes=build_scenes(aspect=aspect),
        voice=default_voice_config(voice_provider, voice_name, strategy=strategy),
        pronunciation={
            "FFNN": "एफ-एफ-एन-एन",
            "MLP": "एम-एल-पी",
            "RAG": "रॅग",
            "HNSW": "एच-एन-एस-डब्ल्यू",
            "DB": "डीबी",
            "NLP": "एन-एल-पी",
            "RoPE": "रोप",
            "ReLU": "रेल्यू",
        },
        max_seconds=900.0 if wide else 180.0,
        rights_confirmed=True,
        synthetic_media_reviewed=True,
    )


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m factory.topics.transformer_vector_db")
    p.add_argument("--id", default="transformer-vector-db-marathi")
    p.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    p.add_argument("--style", default="cartoon", choices=["cartoon", "neon"])
    p.add_argument("--platform", default=None, choices=["both", "youtube", "instagram"])
    p.add_argument("--voice-provider", default="google", choices=["google", "sarvam", "edge"])
    p.add_argument("--voice", default="mr-IN-Chirp3-HD-Charon")
    a = p.parse_args(argv)
    b = build_transformer_brief(
        a.id,
        aspect=a.aspect,
        voice_provider=a.voice_provider,
        voice_name=a.voice,
        style=a.style,
        platform=a.platform,
    )
    out = write_brief(b)
    print(f"wrote {out.relative_to(ROOT)} ({len(b['scenes'])} scenes, aspect={a.aspect}, voice={a.voice})")


if __name__ == "__main__":
    main()
