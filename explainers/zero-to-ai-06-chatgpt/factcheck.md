# Fact-check: zero-to-ai-06-chatgpt

Checked 2026-12-08.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Game | The core task is predicting the next token; the probabilities are illustrative | ✅ | | none |
| Tokens | A token is a whole word or part of a word | ✅ | | Optional ⚠️: real tokenizers split Devanagari differently. Point 2 → "उदा.: मला \| चहा \| आवड \| तो" |
| Map | Similar meanings sit close together in embedding space | ✅ | word2vec: https://ar5iv.labs.arxiv.org/html/1301.3781 | none |
| Direction | man→king ≈ woman→queen | ✅ | "vector(King) − vector(Man) + vector(Woman) … closest to … Queen": https://ar5iv.labs.arxiv.org/html/1301.3781 | none |
| Context | "आंबा गोड आहे" vs "पाय आंबला" are given as **one word with two meanings** | ❌ | आंबा (noun, mango) and आंबला (past tense of the verb आंबणे) are different words, so this is not polysemy. पान really is one word with the senses leaf and page: https://kaikki.org/dictionary/Marathi/meaning/प/पा/पान.html | voiceover → "पण एकाच शब्दाचे वेगवेगळे अर्थ असतात. झाडाचं पान हिरवं आहे, यात पान म्हणजे पर्ण. पुस्तकाचं पान फाटलं, यात पान म्हणजे पृष्ठ. कोणता अर्थ, हे आजूबाजूच्या शब्दांवरून ठरतं." params: left.items → ["\"झाडाचं पान हिरवं\"", "पान = पर्ण"] (icon leaf); right.icon → "book", right.items → ["\"पुस्तकाचं पान फाटलं\"", "पान = पृष्ठ"] |
| Attention | "प्रत्येक शब्द वाक्यातल्या इतर शब्दांकडे बघतो" | ⚠️ | GPT uses causal attention: a token sees only itself and earlier tokens: https://sebastianraschka.com/faq/docs/causal-attention.html | "...प्रत्येक शब्द वाक्यातल्या आधीच्या शब्दांकडे बघतो, आणि ठरवतो कोणाकडे किती लक्ष द्यायचं. ..." (rest unchanged; the शाळा example still works) |
| Transformer | Attention + a feed-forward network = one layer; dozens of layers; introduced in 2017; the T in GPT = Transformer | ✅ | "Attention Is All You Need", NIPS 2017: https://research.google/pubs/attention-is-all-you-need/ | none |
| Probability | The model gives each next token a probability and picks one | ✅ | | none |
| Pretrain (params) | Counter animates to **1,000,000,000** (1 billion) with the label "वजनं (अब्जावधी)" | ❌ misleading number | GPT-3 alone had 175 billion parameters; ChatGPT's current sizes are not disclosed: https://neurips.cc/virtual/2020/poster/18544 | params → `"value": 175000000000, "label": "GPT-3 मधली वजनं", "sub": "सुमारे १७५ अब्ज (२०२०)"`. Add the source to `sources`/research.md |
| Pretrain | "अनेक आठवडे" of training | ⚠️ | Frontier runs are commonly reported at months; not officially disclosed | "...अब्जावधी वजनं, हजारो जीपीयू, आणि आठवडे ते महिने." |
| Pretrain | "हजारो जीपीयू" | ❓ plausible, not officially itemised | GPT-3 paper says only "V100 GPUs on … a cluster provided by Microsoft" | keep |
| Finetune | Human demonstrations + ratings (SFT + RLHF) | ✅ | | none |
| Limits | "सर्वात शक्य असा पुढचा शब्द निवडतं, सत्य तपासत नाही" | ⚠️ | Contradicts the Probability scene, which says it samples one token rather than always taking the top one | "पण लक्षात ठेवा: मॉडेल शक्यतेनुसार पुढचा शब्द निवडतं, स्वतःहून सत्य तपासत नाही. ..." (rest unchanged) |
| Journey | Numbers 1–6 are part numbers, not years | ✅ | | none |

Not reachable for this check (permission timeout): https://arxiv.org/abs/1706.03762 and https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them. Equivalent facts were confirmed through Google Research and ar5iv.

Verdict: FAIL (2 ❌, 3 ⚠️ counting the Tokens "उदा." note).

## Fixes applied
All ❌ and ⚠️ items above were applied word-for-word in `factory/series/zero_to_ai.py` and the brief regenerated. Status: PASS after fixes.
