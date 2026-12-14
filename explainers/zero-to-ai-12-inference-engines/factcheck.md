PASS

# Fact-check: zero-to-ai-12-inference-engines (re-check after fixes)

Re-checked on 2026-12-14 against the regenerated brief.json. I checked `voiceover`, `spoken_voiceover`, `ost`, title/description and the on-screen `params`.
Sources I opened: the NVIDIA inference-optimization blog, the vLLM launch blog, the vLLM paper abstract (arXiv 2309.06180) and the NVIDIA H100 product page. I checked the arithmetic by hand.

All 5 ⚠️ from the first pass are fixed. Result: 0 ❌, 0 ⚠️, 1 ❓ (the next-episode teaser, which is an internal series plan).

## Claims

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Title | "AI चं उत्तर इतकं जलद कसं? (KV Cache, vLLM)" | ✅ (fixed) | Generic framing; it no longer says ChatGPT runs on vLLM. | none |
| 2 | Hook | "ChatGPT ला एकाच वेळी असंख्य प्रश्न, तरी उत्तर लगेच" | ✅ | Acceptable hyperbole. The script only promises "AI चं इंजिन" in general, not ChatGPT's own stack. | none |
| 3 | Recall | 14 GB → 4-bit → ~3.5 GB | ✅ | 7B × 2 B = 14 GB; 7B × 0.5 B = 3.5 GB | none |
| 4 | PrefillDecode | Prefill handles the whole prompt in parallel and keeps the GPU busy; Decode produces one token at a time and is memory-bound; most of the time goes to Decode | ✅ | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | none |
| 5 | MemoryBound | Every decode step reads all the weights; 7B = 14 GB (FP16) | ✅ | NVIDIA blog. Llama-2-7B is 6.74B params ≈ 13.5 GB; "7 × 2" is a fair round figure. | none |
| 6 | MemoryBound | "H100 SXM … कमाल 3350 GB" per second; code `# GB/s, H100 SXM peak` | ✅ (fixed) | https://www.nvidia.com/en-us/data-center/h100/: H100 SXM 3.35 TB/s | none |
| 7 | MemoryBound | 3350 / 14 = 239.3 → 239, "at most" per user | ✅ | Arithmetic 239.29. Framed as an upper bound, and the description says "benchmark नाही". | none |
| 8 | KVCache | A new token needs every earlier token's K and V; without a cache they are recomputed; the cache stores them once | ✅ | NVIDIA blog | none |
| 9 | KVCost | Llama-2 7B: 32 layers, hidden 4096, 2 bytes | ✅ | NVIDIA blog: "2 × 32 × 4096 × 2 bytes" | none |
| 10 | KVCost | per_token 524,288 → "0.52 MB", "half an MB" | ✅ | 2·32·4096·2 = 524,288 B; NVIDIA "≈0.5 MB" | none |
| 11 | KVCost | total 2,147,483,648 → "2.15 GB", "about 2 GB" for 4096 tokens | ✅ | 524,288 × 4096; NVIDIA "≈2 GB" | none |
| 12 | KVCost | spoken "चार हजार शहाण्णव टोकन" vs VO "4096 token" | ✅ (fixed) | Now matches | none |
| 13 | Batching | Load the weights once and compute tokens for many users together | ✅ | NVIDIA blog | none |
| 14 | ContinuousBatching | Static batching waits for the longest request; continuous batching fills the freed slot; the idea comes from the 2022 Orca paper | ✅ | https://www.usenix.org/conference/osdi22/presentation/yu (Orca, OSDI 2022, iteration-level scheduling) | none |
| 15 | MemoryWaste | Old systems reserved maximum length; 60–80% of KV memory wasted, per the vLLM team | ✅ | https://vllm.ai/blog/2023-06-20-vllm: "waste 60% – 80% of memory due to fragmentation and over-reservation" | none |
| 16 | PagedAttention | 2023, UC Berkeley vLLM team; OS-style blocks; block table; waste under 4% | ✅ | vLLM blog: "developed at UC Berkeley", "a mere waste of under 4%" | none |
| 17 | PagedAttention | Grid label "Paged blocks (उदाहरण)" | ✅ (fixed) | The toy grid (about 25% of slots look wasted) is now clearly marked as an example, so it no longer seems to contradict "under 4%". | none |
| 18 | Result | ost "२–४× जास्त throughput"; VO and quote_card "तितक्याच प्रतीक्षा वेळेत 2–4× जास्त throughput"; by "vLLM पेपर (SOSP 2023), जुन्या systems पेक्षा" | ✅ (fixed) | https://arxiv.org/abs/2309.06180: "2-4× with the same level of latency compared to … FasterTransformer and Orca"; the paper appeared at SOSP 2023. The bar chart that showed only 4× is gone. Note: the baselines were the state-of-the-art systems of that time. "जुन्या systems" is acceptable; "तेव्हाच्या आघाडीच्या systems पेक्षा" would be even more precise (optional). | optional: by "— vLLM पेपर (SOSP 2023), तेव्हाच्या आघाडीच्या systems पेक्षा" |
| 19 | Engines | SGLang, NVIDIA's TensorRT-LLM, llama.cpp/Ollama on a laptop | ✅ | https://arxiv.org/abs/2312.07104, https://github.com/NVIDIA/TensorRT-LLM, https://github.com/ggml-org/llama.cpp, https://github.com/ollama/ollama | none |
| 20 | Engines | "सगळ्यांमागे KV Cache आणि batching च्या याच युक्त्या" | ✅ (fixed) | All of them implement a KV cache and request batching. The line no longer claims PagedAttention everywhere. | none |
| 21 | Metrics | TTFT / tokens per sec per user / throughput for everyone combined | ✅ | https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html | none |
| 22 | Recap | Prefill → Decode; KV Cache, batching and PagedAttention are three tricks | ✅ | Consistent with the claims above | none |
| 23 | Outro | Part 13: Diffusion, "noise पासून चित्र" | ❓ internal plan; the description is technically correct (diffusion models generate images by denoising from noise) | n/a | none |
| 24 | Description | 239 token/s and 0.5 MB/token are simple arithmetic; 60–80% and 2–4× are from the vLLM team/paper (2023) | ✅ | As above | none |

## Number checks: spoken_voiceover vs voiceover

All numbers match: सात बी = 7B, चौदा = 14, तीन हजार तीनशे पन्नास = 3350, दोनशे एकोणचाळीस = 239, बत्तीस = 32, चार हजार शहाण्णव = 4096 (both places), दोन = 2, दोन हजार बावीस = 2022, दोन हजार तेवीस = 2023, साठ ते ऐंशी = 60–80, चार टक्के = 4, दोन ते चार = 2–4. H100 is now spoken "एच हंड्रेड एसएक्सएम".

## Non-blocking notes

- The MemoryBound step anchor `{"word": "H100"}` must still match the voiceover token. The voiceover now reads "H100 SXM", so "H100" is still present; check the timing in a `still`.
- `ost` headlines use Devanagari digits (२–४×, ३).

Verdict: PASS: 0 ❌, 0 ⚠️ (one ❓ for the internal next-episode teaser).
