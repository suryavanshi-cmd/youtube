# Fact-check: inference-engine-marathi

Checked: 2026-12-10, second pass, after the coordinator applied the 7 fixes from the first pass.
Scope: title, title_variants, description, every scene's `voiceover`, `spoken_voiceover`, `ost` and visual `params`.
Primary sources re-read: vLLM paper abstract (arXiv 2309.06180), NVIDIA TensorRT-LLM speculative decoding blog, NVIDIA H100 product page. Other evidence comes from independent primary sources (Orca at OSDI'22, llama.cpp repo and GGUF model cards).

## Claims

| # | Scene / field | Claim (current text) | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | title | "AI ला चालवतं कोण? Inference Engine सोप्या मराठीत". It no longer implies the video names ChatGPT's engine. | ✅ (fixed) | — | — |
| 2 | Hook voiceover | "ChatGPT सारख्या AI चा brain म्हणजे model". This is a generic statement: chatbots run on a model. | ✅ | https://arxiv.org/abs/2309.06180 (LLM serving context) | — |
| 3 | title_variants[1], description, RecipeKitchen VO and items, Scheduler node sub | "अनेक users / अनेक लोकांना एकाच वेळी / अनेक orders / अनेक prompts". Batching serves many requests at once on one GPU. | ✅ (fixed) | https://arxiv.org/abs/2309.06180 ; https://www.usenix.org/conference/osdi22/presentation/yu | — |
| 4 | RecipeKitchen left.items | A model is a weights file and does not run by itself. | ✅ | https://github.com/ggml-org/llama.cpp | — |
| 5 | Scheduler voiceover | A scheduler decides which request goes to the GPU and when. | ✅ | https://www.usenix.org/conference/osdi22/presentation/yu | — |
| 6 | Scheduler params.load | "Request queue" is a label, not a number. | ✅ (fixed) | — | — |
| 7 | GPUHero ost/voiceover/spoken | "एका H100 SXM GPU मध्ये फक्त 80 GB memory". This matches the brief's own NVIDIA source (SXM 80 GB, NVL 94 GB). The spoken "ऐंशी" matches 80. | ✅ (fixed) | https://www.nvidia.com/en-in/data-center/h100/ | — |
| 8 | GPUHero params.label | The Blender counter label still reads "H100" while it counts to 80 GB. The ost and VO say SXM, so viewers get the context, but the on-chip label alone shows the old generalisation. | ⚠️ (minor) | https://www.nvidia.com/en-in/data-center/h100/ | `"label": "H100 SXM"`. Latin is fine because this is a Blender param. |
| 9 | Pronunciation | "H100" → "एच-हंड्रेड" and "SXM" → "एस-एक्स-एम". These match how Marathi tech speakers say them. | ✅ (fixed) | — | — |
| 10 | ContinuousBatching VO | With static batching everyone waited for the longest answer. With continuous batching a new request joins as soon as one finishes. | ✅ | https://www.usenix.org/conference/osdi22/presentation/yu ; https://www.anyscale.com/blog/continuous-batching-llm-inference | — |
| 11 | ContinuousBatching badge, CheatSheet row 1 | "GPU सतत कामात". This describes high utilisation and is not an absolute claim. | ✅ (fixed) | https://www.anyscale.com/blog/continuous-batching-llm-inference | — |
| 12 | PagedAttention VO | Older systems reserved a large KV region and much of it stayed empty. PagedAttention uses small blocks, like OS memory pages. | ✅ (the paper reports existing systems use only 20–38% of KV cache for real tokens, and it models the design on OS virtual memory paging) | https://arxiv.org/abs/2309.06180 | Optional: "RAM pages" → "virtual memory pages". |
| 13 | PaperResult VO/ost/params, CheatSheet row 2 | 2–4× more throughput than older systems; "vLLM paper, 2023". The spoken "दोन ते चार पट" matches. | ✅ | https://arxiv.org/abs/2309.06180 (abstract: "2-4×… compared to… FasterTransformer and Orca"; SOSP 2023) | — |
| 14 | Quantization VO + params | 4-bit in llama.cpp takes an 8B model from about 16 GB (FP16) to about 4–5 GB, which runs on a laptop. | ✅ | https://github.com/ggml-org/llama.cpp ; https://huggingface.co/bartowski/Meta-Llama-3-8B-Instruct-GGUF (Q4_K_M ≈ 4.9 GB) | Optional wording: "दाबतात" → "compress करतात". |
| 15 | Quantization `vs`, CheatSheet row 3 | "३–४× कमी memory". 16 GB → 4–5 GB is a 3.2–4× cut. | ✅ (fixed) | Same as #14 | — |
| 16 | Speculative VO (mechanism) | A small model drafts and the large model checks the draft all at once. | ✅ (the draft-target method NVIDIA benchmarked) | https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/ | — |
| 17 | Speculative VO, CheatSheet row 4 | "NVIDIA नुसार… ३.६ पटीपर्यंत" / "TensorRT-LLM: ≤3.6×". It is attributed to the vendor and phrased as "up to". NVIDIA's best case is 3.61× on 4× H200 with a 405B target and a 3B draft. The spoken "तीन पूर्णांक सहा" matches. | ✅ | Same URL as #16 | Optional: "NVIDIA च्या स्वतःच्या test नुसार…" |
| 18 | voiceover vs spoken_voiceover numbers | 80/ऐंशी, 2–4/दोन ते चार, ३.६/तीन पूर्णांक सहा, चार/चार. Scenes without spoken_voiceover rely on the pronunciation map and are consistent. | ✅ | — | — |
| 19 | Description sources | The 4 URLs listed resolve and support their claims. The anyscale and H100 URLs appear only in `sources`. | ✅ (note) | — | Optional: add both URLs to the description. |
| 20 | ost digits (style) | "त्याच GPU वर 2–4×…" and "H100 SXM: फक्त 80 GB" use Latin digits. There is no 5, so the Kalam ऽ issue doesn't apply. | ✅ (note) | AGENTS.md | Optional: Devanagari "२–४×", "८० GB". |

## Summary

- ❌ wrong: 0
- ⚠️ imprecise: 1 (#8, the GPUHero counter label "H100", which should be "H100 SXM")
- All 7 first-pass fixes are in brief.json and are factually sound. No new problems came from the edits.

VERDICT: PASS
