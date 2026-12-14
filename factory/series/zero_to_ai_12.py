"""शून्य ते AI — भाग १२: Inference engines (vLLM, KV cache, batching).

Source of truth for explainers/zero-to-ai-12-inference-engines/brief.json. Edit here and run:
    python -m factory.series.zero_to_ai_12
Until the owner confirms rights and the synthetic-media review (CONFIRMED below), it writes brief.draft.json,
which the validator and the test suite skip. Set CONFIRMED = True only on the owner's yes.
First episode that mixes canvas scenes (Gappu explains) with Manim scenes (code-driven animation + real code).
Facts: explainers/zero-to-ai-12-inference-engines/research.md; checked in factcheck.md.
"""
import copy
import json
from pathlib import Path

from explainer.brief import NEW_BRIEF_CAMERA

CONFIRMED = False  # owner's yes on rights + synthetic-media disclosure (set only when they say so)

ROOT = Path(__file__).resolve().parents[2]
ID = "zero-to-ai-12-inference-engines"
base = json.loads((ROOT / "explainers/zero-to-ai-06-chatgpt/brief.json").read_text(encoding="utf-8"))
COMMON = {k: copy.deepcopy(base[k]) for k in ["channel", "language", "kind", "made_for_kids", "format", "theme",
                                              "host", "captions", "music"]}
COMMON["theme"]["camera"] = dict(NEW_BRIEF_CAMERA)  # bigger, zoomed-in canvas visuals (owner default)
COMMON["voice"] = {"provider": "google", "voice": "mr-IN-Chirp3-HD-Charon", "model": "", "rate": "+10%",
                   "pitch": "+0Hz", "lead": 0.15, "tail": 0.25}
COMMON["format"]["max_seconds"] = 180


def secs(vo: str) -> int:
    return max(4, min(20, round(len(vo) / 15 + 1)))


def S(name, tpl, ost, vo, params=None, pose="explain", spoken=None, host=None):
    """Canvas scene, Gappu (half mode) explains."""
    p = dict(params or {})
    p.setdefault("host", host or {"pose": pose})
    sc = {"name": name, "template": tpl, "seconds": secs(spoken or vo), "ost": ost, "voiceover": vo, "params": p}
    if spoken:
        sc["spoken_voiceover"] = spoken
    return sc


def M(name, tpl, ost, vo, params, spoken=None):
    """Manim scene: full-width board, no presenter; captions move to the bottom (host mode off)."""
    p = dict(params)
    p["host"] = {"mode": "off"}
    sc = {"name": name, "engine": "manim", "template": tpl, "seconds": secs(spoken or vo), "ost": ost,
          "voiceover": vo, "params": p}
    if spoken:
        sc["spoken_voiceover"] = spoken
    return sc


SOURCES = [
    "https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/",
    "https://www.nvidia.com/en-us/data-center/h100/",
    "https://arxiv.org/abs/2309.06180",
    "https://vllm.ai/blog/2023-06-20-vllm",
    "https://www.usenix.org/conference/osdi22/presentation/yu",
    "https://arxiv.org/abs/2312.07104",
    "https://github.com/NVIDIA/TensorRT-LLM",
    "https://github.com/ggml-org/llama.cpp",
    "https://github.com/ollama/ollama",
    "https://huggingface.co/docs/text-generation-inference/index",
    "https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html",
]

SCENES = [
    S("Hook", "host_talk", "उत्तर इतकं जलद कसं?",
      "ChatGPT ला एकाच वेळी असंख्य प्रश्न, तरी उत्तर लगेच. कसं? आज बघूया AI चं इंजिन.",
      {"title": "शून्य ते AI", "sub": "भाग १२: Inference engines", "icons": ["robot", "bolt", "users", "chip"]},
      spoken="चॅटजीपीटीला एकाच वेळी असंख्य प्रश्न, तरी उत्तर लगेच. कसं? आज बघूया एआयचं इंजिन.",
      host={"mode": "full", "pose": "wow"}),
    S("Recall", "flow_chain", "मागच्या भागात: Quantization",
      "मागच्या भागात model लहान केलं. आज: उत्तर देणं, म्हणजे Inference, इतकं जलद कसं?",
      {"direction": "horizontal", "nodes": [{"icon": "database", "label": "14 GB"}, {"icon": "tool", "label": "4-bit"},
                                            {"icon": "bolt", "label": "~3.5 GB"}]},
      spoken="मागच्या भागात मॉडेल लहान केलं. आज: उत्तर देणं, म्हणजे इन्फरन्स, इतकं जलद कसं?"),
    S("PrefillDecode", "compare_split", "Prefill आणि Decode",
      "उत्तराचे दोन टप्पे. Prefill: तुमचा पूर्ण prompt एकदम, parallel. Decode: उत्तर एका वेळी एकच token, loop मध्ये. आणि वेळ जातो Decode मध्ये.",
      {"left": {"title": "Prefill", "icon": "text", "items": ["पूर्ण prompt एकदम", "parallel", "GPU busy"], "good": True},
       "right": {"title": "Decode", "icon": "clock", "items": ["एक-एक token", "loop", "memory वर अडतो"], "good": False},
       "vs": "→"},
      spoken="उत्तराचे दोन टप्पे. प्रीफिल: तुमचा पूर्ण प्रॉम्प्ट एकदम, पॅरलल. डीकोड: उत्तर एका वेळी एकच टोकन, लूपमध्ये. आणि वेळ जातो डीकोडमध्ये."),
    M("MemoryBound", "code_trace", "अडथळा = Memory",
      "कारण प्रत्येक token साठी GPU ला सगळे weights memory तून वाचावे लागतात: 7B model, 14 GB. H100 SXM दर सेकंदाला कमाल 3350 GB वाचतो. भागाकार: एका user ला जास्तीत जास्त 239 token दर सेकंदाला.",
      {"title": "speed_limit.py",
       "code": ["weights_gb = 7 * 2      # 7B x 2 bytes", "bandwidth = 3350        # GB/s, H100 SXM peak",
                "max_tps = bandwidth / weights_gb", "print(round(max_tps))"],
       "steps": [{"line": 1, "at": {"word": "7B"}, "vars": {"weights_gb": "14"}},
                 {"line": 2, "at": {"word": "H100"}, "vars": {"bandwidth": "3350"}},
                 {"line": 3, "at": {"word": "भागाकार"}, "vars": {"max_tps": "239.3"}},
                 {"line": 4, "at": 0.85, "out": "239  ← जास्तीत जास्त"}],
       "vars_title": "variables", "out_title": "output"},
      spoken="कारण प्रत्येक टोकनसाठी जीपीयूला सगळे वेट्स मेमरीतून वाचावे लागतात: सात बी मॉडेल, चौदा जीबी. एच हंड्रेड एसएक्सएम दर सेकंदाला कमाल तीन हजार तीनशे पन्नास जीबी वाचतो. भागाकार: एका युजरला जास्तीत जास्त दोनशे एकोणचाळीस टोकन दर सेकंदाला."),
    M("KVCache", "kv_cache", "KV Cache = वही",
      "नवा token लिहिताना model ला प्रत्येक जुन्या token चे Key आणि Value लागतात. Cache नसेल, तर ते दर पायरीला पुन्हा मोजायचे: एक, दोन, तीन, चार, पाच. KV Cache म्हणजे वही: एकदा मोजलं, लिहून ठेवलं. मग फक्त नवा token.",
      {"tokens": ["मी", "शाळेत", "गेलो", "आणि", "तिथे"], "top": "Without cache", "bottom": "With KV cache",
       "start": 0.12, "end": 0.78},
      spoken="नवा टोकन लिहिताना मॉडेलला प्रत्येक जुन्या टोकनचे की आणि व्हॅल्यू लागतात. कॅशे नसेल, तर ते दर पायरीला पुन्हा मोजायचे: एक, दोन, तीन, चार, पाच. केव्ही कॅशे म्हणजे वही: एकदा मोजलं, लिहून ठेवलं. मग फक्त नवा टोकन."),
    M("KVCost", "code_trace", "पण वहीला जागा लागते",
      "पण वहीला जागा लागते. Llama-2 7B: दोन, गुणिले 32 layers, गुणिले 4096, गुणिले 2 bytes. म्हणजे प्रत्येक token ला अर्धा MB. 4096 token? सुमारे 2 GB!",
      {"title": "kv_size.py",
       "code": ["layers, hidden, nbytes = 32, 4096, 2", "per_token = 2 * layers * hidden * nbytes",
                "print(per_token / 1e6, 'MB')", "total = per_token * 4096", "print(total / 1e9, 'GB')"],
       "steps": [{"line": 1, "at": {"word": "Llama"}, "vars": {"layers": "32", "hidden": "4096"}},
                 {"line": 2, "at": {"word": "गुणिले"}, "vars": {"per_token": "524,288"}},
                 {"line": 3, "at": {"word": "अर्धा"}, "out": "0.52 MB"},
                 {"line": 4, "at": {"word": "4096", "n": 2}, "vars": {"total": "2,147,483,648"}},
                 {"line": 5, "at": {"word": "GB"}, "out": "2.15 GB"}],
       "out_title": "output"},
      spoken="पण वहीला जागा लागते. लामा टू सात बी: दोन, गुणिले बत्तीस लेयर्स, गुणिले चार हजार शहाण्णव, गुणिले दोन बाइट्स. म्हणजे प्रत्येक टोकनला अर्धा एमबी. चार हजार शहाण्णव टोकन? सुमारे दोन जीबी!"),
    S("Batching", "kitchen", "Batching: एक तवा, अनेक पोळ्या",
      "युक्ती: weights एकदा आणले, की अनेक users चे token एकत्र मोजा. एक तवा, अनेक पोळ्या. यालाच म्हणतात batching.",
      {"phase": "gpu", "title": "Batching", "dishes": ["A", "B", "C", "D"], "helpers": 32, "unit": "पोळ्या"},
      spoken="युक्ती: वेट्स एकदा आणले, की अनेक युजर्सचे टोकन एकत्र मोजा. एक तवा, अनेक पोळ्या. यालाच म्हणतात बॅचिंग."),
    M("ContinuousBatching", "batching", "Static vs Continuous",
      "जुनी पद्धत, static batching: सगळ्यात लांब उत्तर संपेपर्यंत सगळे थांबतात. Continuous batching मध्ये उत्तर संपताच नवा request त्या जागी. ही कल्पना 2022 च्या Orca पेपरची.",
      {"requests": [3, 8, 4, 6, 2, 5, 7, 3], "slots": 4, "top": "Static batching",
       "bottom": "Continuous batching", "start": 0.08, "end": 0.8, "done_label": "सगळे पूर्ण: step"},
      spoken="जुनी पद्धत, स्टॅटिक बॅचिंग: सगळ्यात लांब उत्तर संपेपर्यंत सगळे थांबतात. कंटिन्युअस बॅचिंगमध्ये उत्तर संपताच नवा रिक्वेस्ट त्या जागी. ही कल्पना दोन हजार बावीसच्या ओर्का पेपरची."),
    M("MemoryWaste", "paged_kv", "जुनी पद्धत: जागा वाया",
      "आता memory. जुन्या systems प्रत्येक request साठी जास्तीत जास्त लांबीची जागा आधीच राखून ठेवायच्या. vLLM टीमच्या मोजणीनुसार, 60 ते 80 टक्के KV memory वाया!",
      {"requests": [{"name": "A", "len": 5, "max": 14}, {"name": "B", "len": 10, "max": 14},
                    {"name": "C", "len": 3, "max": 14}],
       "cols": 8, "rows": 6, "block": 4, "mode": "reserve",
       "labels": {"reserve": "Reserve max length", "waste": "वाया"}},
      spoken="आता मेमरी. जुन्या सिस्टिम्स प्रत्येक रिक्वेस्टसाठी जास्तीत जास्त लांबीची जागा आधीच राखून ठेवायच्या. व्हीएलएलएम टीमच्या मोजणीनुसार, साठ ते ऐंशी टक्के केव्ही मेमरी वाया!"),
    M("PagedAttention", "paged_kv", "vLLM: PagedAttention",
      "2023 मध्ये UC Berkeley च्या vLLM टीमचा उपाय: PagedAttention. OS सारखी memory छोट्या blocks मध्ये, कुठेही. Block table पत्ता लक्षात ठेवतो. वाया फक्त 4 टक्क्यांखाली.",
      {"requests": [{"name": "A", "len": 5, "max": 14}, {"name": "B", "len": 10, "max": 14},
                    {"name": "C", "len": 3, "max": 14}],
       "cols": 8, "rows": 6, "block": 4, "mode": "paged",
       "labels": {"paged": "Paged blocks (उदाहरण)", "waste": "वाया", "table": "block table"}},
      spoken="दोन हजार तेवीसमध्ये यूसी बर्कलेच्या व्हीएलएलएम टीमचा उपाय: पेज्ड अटेन्शन. ओएस सारखी मेमरी छोट्या ब्लॉक्समध्ये, कुठेही. ब्लॉक टेबल पत्ता लक्षात ठेवतो. वाया फक्त चार टक्क्यांखाली."),
    S("Result", "quote_card", "२–४× जास्त throughput",
      "पेपरनुसार निकाल: तितक्याच प्रतीक्षा वेळेत 2 ते 4 पट जास्त throughput!",
      {"text": "तितक्याच प्रतीक्षा वेळेत 2–4× जास्त throughput", "highlight": ["2–4×", "throughput"],
       "by": "— vLLM पेपर (SOSP 2023), तेव्हाच्या आघाडीच्या systems पेक्षा"},
      spoken="पेपरनुसार निकाल: तितक्याच प्रतीक्षा वेळेत दोन ते चार पट जास्त थ्रूपुट!",
      pose="wow"),
    S("Engines", "icon_grid", "Inference engines",
      "vLLM एकटा नाही: SGLang, NVIDIA चा TensorRT-LLM, आणि laptop वर llama.cpp, Ollama. सगळ्यांमागे KV Cache आणि batching च्या याच युक्त्या.",
      {"cols": 2, "items": [{"icon": "bolt", "label": "vLLM"}, {"icon": "network", "label": "SGLang"},
                            {"icon": "chip", "label": "TensorRT-LLM"}, {"icon": "phone", "label": "llama.cpp / Ollama"}]},
      spoken="व्हीएलएलएम एकटा नाही: एसजी लँग, एनव्हिडियाचा टेन्सर आरटी एलएलएम, आणि लॅपटॉपवर लामा डॉट सीपीपी, ओलामा. सगळ्यांमागे केव्ही कॅशे आणि बॅचिंगच्या याच युक्त्या."),
    S("Metrics", "list_reveal", "वेग मोजायचे ३ आकडे",
      "वेगाचे तीन आकडे: TTFT, पहिला token किती लवकर. Tokens per second, एका user चा वेग. Throughput, सगळ्यांचा मिळून.",
      {"title": "३ आकडे", "points": ["TTFT = पहिला token", "Tokens/sec = एका user चा वेग", "Throughput = सगळ्यांचा मिळून"],
       "icons": ["clock", "bolt", "users"]},
      spoken="वेगाचे तीन आकडे: टीटीएफटी, पहिला टोकन किती लवकर. टोकन्स पर सेकंद, एका युजरचा वेग. थ्रूपुट, सगळ्यांचा मिळून.",
      pose="talk"),
    S("Recap", "flow_chain", "आजचं सार",
      "थोडक्यात: Prefill, मग Decode. KV Cache, batching आणि PagedAttention, या तीन युक्त्यांमुळे उत्तर जलद.",
      {"direction": "vertical", "nodes": [{"icon": "text", "label": "Prefill → Decode"}, {"icon": "book", "label": "KV Cache"},
                                          {"icon": "users", "label": "Batching"}, {"icon": "database", "label": "PagedAttention"}]},
      spoken="थोडक्यात: प्रीफिल, मग डीकोड. केव्ही कॅशे, बॅचिंग आणि पेज्ड अटेन्शन, या तीन युक्त्यांमुळे उत्तर जलद.",
      pose="thumbs"),
    S("Outro", "host_talk", "मराठी सेन्स",
      "पुढच्या भागात: noise पासून चित्र कसं बनतं? Diffusion! फॉलो करा.",
      {}, spoken="पुढच्या भागात: नॉइज पासून चित्र कसं बनतं? डिफ्युजन! फॉलो करा.",
      host={"mode": "full", "pose": "wave", "say": "भाग १३: Diffusion!"}),
]


def build() -> dict:
    b = copy.deepcopy(COMMON)
    b.update({
        "id": ID,
        "title": "शून्य ते AI — भाग १२: AI चं उत्तर इतकं जलद कसं? (KV Cache, vLLM) #Shorts",
        "description": ("AI model उत्तर देताना आत काय चालतं? Prefill आणि Decode, KV Cache, batching, "
                        "आणि vLLM चं PagedAttention — code आणि animation सह, सोप्या मराठीत.\n\n"
                        "आकडे: speed limit (239 token/s) आणि KV cache (0.5 MB/token) हे सोपं गणित आहे, benchmark नाही. "
                        "60–80% memory वाया आणि 2–4× throughput हे vLLM टीम/पेपरचे (2023) आकडे.\n\n"
                        "मालिका: शून्य ते AI — ० आणि १ पासून AI पर्यंत.\n\n#मराठी #AI #Marathi #Shorts"),
        "tags": ["मराठी", "Marathi", "शून्य ते AI", "AI", "Shorts", "vLLM", "KV cache", "LLM inference",
                 "PagedAttention", "batching"],
        "sources": SOURCES,
        "rights_confirmed": CONFIRMED,
        "synthetic_media_reviewed": CONFIRMED,
        "scenes": SCENES,
    })
    order = ["id", "channel", "language", "kind", "title", "description", "tags", "sources", "rights_confirmed",
             "made_for_kids", "synthetic_media_reviewed", "format", "voice", "music", "theme", "host", "captions",
             "scenes"]
    return {k: b[k] for k in order}


if __name__ == "__main__":
    out = ROOT / "explainers" / ID / ("brief.json" if CONFIRMED else "brief.draft.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    b = build()
    out.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(ID, len(b["scenes"]), "scenes ~", sum(s["seconds"] for s in b["scenes"]), "s")
