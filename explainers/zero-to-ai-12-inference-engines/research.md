# Research: शून्य ते AI भाग १२ — Inference engines: vLLM, KV cache, batching

Checked 2026-12-13. Time-sensitive facts (TGI status, vLLM version, TensorRT-LLM news) are dated below.
Reuses verified facts from `explainers/llm-inference-marathi/research.md` and `factcheck.md` (NVIDIA inference-optimization blog, PASS 2026-12-10).
Part 6 covered tokens/attention/next-token; part 11 covered quantization (16-bit -> 4-bit). This part builds on both.

## Summary (simplest correct story, 7 beats)
1. **Training vs inference.** Training = learning the weights (once, huge cost). Inference = using the finished model to answer. This video is only about inference.
2. **One token per trip.** The model writes one token per forward pass, then feeds it back. Prefill = the whole prompt is processed in parallel (fast, GPU compute busy). Decode = one token at a time (GPU waits on memory).
3. **Why decode is slow: memory, not maths.** Every new token needs the GPU to read all the weights from memory. NVIDIA: decode is "memory-bound"; transfer speed of weights/keys/values dominates latency. Simplified ceiling = bandwidth / model bytes (derived arithmetic below).
4. **KV cache = notebook.** Attention needs each past token's Key (K) and Value (V). Instead of recomputing them for every new token, save them once. Cost: memory grows linearly with tokens, about 0.5 MB per token for Llama-2-7B, 800 KB for OPT-13B.
5. **Batching = cook for many orders together.** Weights are read once per step and used for many users' requests, so throughput rises. Static batching makes everyone wait for the longest answer; continuous (iteration-level) batching (Orca, OSDI 2022) lets finished requests leave and new ones join at every step.
6. **vLLM + PagedAttention = paging like an OS.** Old systems reserved one big contiguous KV block per request, wasting 60-80% (vLLM team's measurement). PagedAttention stores KV in small fixed blocks (16 tokens) mapped by a block table, so waste falls below 4% and 2-4x more throughput (paper, vs FasterTransformer/Orca).
7. **The engine family + the three numbers to remember.** vLLM, SGLang, TensorRT-LLM, llama.cpp/Ollama (TGI now in maintenance mode). Metrics: TTFT, tokens/sec per user, total throughput. Answer to the hook: the speed comes from software tricks (KV cache, batching, paging) as much as from bigger GPUs.

## Verified facts table

### A. Inference basics
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| Prefill processes input tokens to compute keys and values; "effectively saturates GPU utilization" | qualitative | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high. Read 2026-12-13. |
| Decode generates output tokens "autoregressively one at a time"; it is "a memory-bound operation" - weight/KV transfer speed dominates latency, not compute | qualitative | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high. Matches earlier factcheck PASS. |
| Transformer / self-attention origin | June 2017, arXiv:1706.03762 | https://arxiv.org/abs/1706.03762 | high. Part 6 callback only. |
| NVIDIA H100 SXM: 80 GB memory, 3.35 TB/s bandwidth | 80 GB, 3.35 TB/s (H100 NVL is different: 94 GB, 3.9 TB/s - do not mix) | https://www.nvidia.com/en-us/data-center/h100/ | high. Vendor spec. |
| **Derived (our arithmetic, label as "सोपं गणित", not a benchmark):** 7B model in FP16 = 7B x 2 bytes = 14 GB. Reading 14 GB per token at 3,350 GB/s gives at most ~239 tokens/s for ONE user (3350 / 14). In 4-bit (~3.5 GB, part 11) the ceiling is ~957 tokens/s | 14 GB; 3350/14 = 239; 3350/3.5 = 957 | 14 GB: NVIDIA blog above ("7B * sizeof(FP16) ~= 14 GB"); bandwidth: NVIDIA H100 page above | Ideal upper bound. Ignores KV reads, overheads, 4-bit scale metadata. Say "जास्तीत जास्त / theoretical". Good link to part 11. |

### B. KV cache
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| Per-token KV size formula: 2 x num_layers x (num_heads x dim_head) x bytes per value (the 2 = K and V) | formula | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high. Exact page wording: "2 * (num_layers) * (num_heads * dim_head) * precision_in_bytes". |
| **Worked example A, OPT-13B:** 2 x 5120 (hidden) x 40 (layers) x 2 bytes (FP16) = 819,200 B, paper rounds to **800 KB per token**. Max 2048 tokens -> **1.6 GB per request** | 800 KB/token; 1.6 GB/request | https://arxiv.org/abs/2309.06180 (HTML: https://arxiv.org/html/2309.06180) | high. Arithmetic checked: 2x5120x40x2 = 819,200; x2048 = 1,677,721,600 B. |
| **Worked example B, Llama-2-7B (NVIDIA's numbers):** 32 layers, hidden 4096, FP16 -> 2 x 32 x 4096 x 2 = 524,288 B = **0.5 MB per token** (512 KiB). 4096 tokens -> 2,147,483,648 B = **~2 GB** (NVIDIA writes "~2 GB", batch size 1) | 0.5 MB/token; ~2 GB for 4096 tokens | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high for the NVIDIA example. The per-token 0.5 MB is our division of NVIDIA's setup. Llama-2-7B uses standard multi-head attention (hidden = heads x head_dim); later models using GQA have much smaller KV per token - say "वेगवेगळ्या मॉडेलला वेगवेगळं". I could not re-fetch the Llama-2 config (HF returned 401), so the layer/hidden numbers rest on the NVIDIA page. |
| KV cache grows linearly with tokens (size = per-token x number of tokens x batch) | linear | NVIDIA blog (formula "batch_size x sequence_length x 2 x num_layers x hidden_size x sizeof(FP16)") | high. Visual: bar grows one slice per token. |
| For LLaMA-13B one sequence's KV cache "takes up to 1.7 GB" | 1.7 GB | https://vllm.ai/blog/2023-06-20-vllm | high (vLLM team). Slightly different from 1.6 GB (OPT-13B); do not show both. Pick OPT-13B/paper or Llama-7B/NVIDIA. |
| In a 13B-on-A100-40GB setup: weights 26 GB (~65%), KV cache ~12 GB (~30%) | 26 GB / 12 GB of 40 GB | https://arxiv.org/html/2309.06180 (Table 1) | high. Shows KV cache is the next big memory consumer after weights. |
| Without cache, K/V of all earlier tokens are recomputed each step; with cache, decode step only computes new token's K/V and attends over saved ones | O(n^2) vs O(n) per sequence step (earlier checked) | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high. Pitfall: prefill attention is still quadratic in prompt length; cache avoids recompute during decode. |

### C. Batching
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| Static batching: "all requests in the batch must wait until the longest request is finished" | qualitative | https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/ | high. |
| Continuous / in-flight batching: "the server runtime immediately evicts finished sequences from the batch" and new requests take the slot | qualitative | same NVIDIA blog | high. |
| Orca: "A Distributed Serving System for Transformer-Based Generative Models"; Yu, Jeong, Kim, Kim, Chun (Seoul National University, FriendliAI); OSDI '22, Carlsbad, July 2022, pp. 521-538. Two ideas: **iteration-level scheduling** (scheduler runs one iteration, then can swap requests) and **selective batching** | July 2022 | https://www.usenix.org/conference/osdi22/presentation/yu | high. |
| Orca reported **36.9x** higher throughput than NVIDIA FasterTransformer at the same latency on GPT-3 175B | 36.9x | https://www.usenix.org/conference/osdi22/presentation/yu | high that the abstract says it. It is a best case against a baseline that cannot do iteration-level scheduling; the page renders it "36:9x" (typo). Prefer saying "तब्बल ३६ पट (त्यांच्या चाचणीत)". |
| Batching raises GPU utilization and throughput because weights are loaded once per step and shared by all requests in the batch | qualitative | NVIDIA blog (batching section) | high on the claim; the "weights read once" sentence is our plain-words restatement of decode being weight-transfer-bound. |
| Throughput units are only comparable for the same tokenizer (tokens differ per model) | caveat | NVIDIA blog | high. Pitfall for comparing tokens/s across models. |

### D. vLLM and PagedAttention
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| Paper: "Efficient Memory Management for Large Language Model Serving with PagedAttention"; Kwon, Li, Zhuang, Sheng, Zheng, Yu, Gonzalez, Zhang, Stoica; arXiv v1 12 Sep 2023; comment "SOSP 2023" | Sep 2023 | https://arxiv.org/abs/2309.06180 | high. |
| vLLM announced on the vLLM blog 20 June 2023; authors mostly UC Berkeley (Sky Computing Lab). PyPI first release 0.0.1 dated 19 June 2023 | 2023-06-20 (blog); 2023-06-19 (first PyPI release) | https://vllm.ai/blog/2023-06-20-vllm ; https://pypi.org/project/vllm/ ; origin: https://github.com/vllm-project/vllm | high. Say "जून २०२३ मध्ये ओपन-सोर्स". |
| Existing systems waste **60%-80%** of KV memory through fragmentation and over-reservation | 60-80% | https://vllm.ai/blog/2023-06-20-vllm | high; vLLM team's own measurement. |
| Paper's measurement: existing systems actually use only **20.4%-38.2%** of KV cache memory for real token states | 20.4-38.2% | https://arxiv.org/html/2309.06180 | high. Consistent with 60-80% waste (100 - 38.2 = 61.8; 100 - 20.4 = 79.6). Two sources (blog + paper). |
| vLLM's waste is only in the last block of each sequence: under **4%** | <4% | https://vllm.ai/blog/2023-06-20-vllm | high (vLLM team). Paper abstract: "near-zero waste". |
| Idea: borrow virtual memory/paging from operating systems. KV cache split into fixed-size blocks that need not be contiguous; a **block table** maps logical blocks to physical blocks; blocks allocated on demand | qualitative | https://arxiv.org/abs/2309.06180 ; https://vllm.ai/blog/2023-06-20-vllm | high. |
| Default block size **16 tokens** | 16 | https://arxiv.org/html/2309.06180 | high for the paper. The vLLM design docs only use 16 as an example (https://docs.vllm.ai/en/latest/design/paged_attention/) and the launch blog gives no number. Safe wording: "पेपरमध्ये १६ टोकनचा ब्लॉक". Current vLLM default may differ by hardware/version: not verified. |
| Sharing: blocks shared between sequences (parallel sampling, beam search) with reference counting and copy-on-write | qualitative | https://vllm.ai/blog/2023-06-20-vllm ; paper | high. |
| Memory saved by sharing (OPT-13B): parallel sampling 6.1-9.8% (Alpaca), 16.2-30.5% (ShareGPT); beam search 37.6-55.2% (Alpaca), 44.3-66.3% (ShareGPT). Launch blog: "up to 55%" for parallel sampling and beam search | see left | https://arxiv.org/html/2309.06180 ; https://vllm.ai/blog/2023-06-20-vllm | high but the blog's "up to 55%" and paper ranges differ in framing - record both, use only the paper's ranges if at all. |
| Paper headline: vLLM improves throughput **2-4x** vs FasterTransformer and Orca at same latency; bigger gains with longer sequences, larger models, complex decoding | 2-4x | https://arxiv.org/abs/2309.06180 | high. |
| vLLM processes **2.2x** more requests at once than Orca (Oracle) and **4.3x** more than Orca (Max) on OPT-13B/ShareGPT | 2.2x; 4.3x | https://arxiv.org/html/2309.06180 | high. Good "more users fit in same GPU" visual. |
| Launch blog (vLLM team's own claim): up to **24x** vs Hugging Face Transformers, up to **3.5x** vs TGI. One completion per request: 14-24x vs HF, 2.2-2.5x vs TGI. Hardware: LLaMA-7B on A10G, LLaMA-13B on A100 40GB; ShareGPT lengths | 14-24x HF; up to 3.5x TGI | https://vllm.ai/blog/2023-06-20-vllm | high that they said it. **Attribute** ("vLLM टीमच्या मते"), 2023, specific hardware; HF/TGI have since improved. |
| vLLM V1 engine alpha announced 27 Jan 2025: "up to 1.7x higher throughput" vs V0 (without multi-step scheduling). V1 became default from v0.8.0 | 1.7x; Jan 2025 | https://vllm.ai/blog/2025-01-27-v1-alpha-release ; https://developers.redhat.com/articles/2025/01/28/vllm-v1-a-major-upgrade-vllms-core-architecture | med: the "default since 0.8.0" detail comes from a search summary quoting the vLLM GitHub README/Red Hat article, not re-read in full. Optional; skip if unsure. |
| vLLM current release on PyPI | 0.35.0, 8 Dec 2026 (checked 2026-12-13) | https://pypi.org/project/vllm/ | high today, stale soon. Do NOT put a version number on screen. |
| vLLM is open-source, runs on NVIDIA/AMD/Intel GPUs, CPUs and plugins for TPU, Gaudi, Ascend, Apple Silicon etc.; ~98.8k GitHub stars on fetch day | ~98.8k stars | https://github.com/vllm-project/vllm | med for stars (changes daily; say "लाखाच्या जवळ" or skip). |
| Automatic prefix caching: reuse the KV cache of a shared beginning (system prompt, same document, earlier chat turns) to skip recomputing prefill | qualitative | https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/ | med: docs page does not clearly state whether it is on by default; V1 blog says prefix caching on by default. Do not claim a default. |

### E. Other engines (as of 2026-12-13)
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| **TensorRT-LLM** (NVIDIA): open-source library "for optimizing LLM and Visual Gen inference"; custom kernels, quantization (FP8, FP4), speculative decoding, prefill-decode disaggregation. README: "now fully open-source" (news dated 22 Mar, year not shown on page) | checked 2026-12-13 | https://github.com/NVIDIA/TensorRT-LLM | high for description. NVIDIA GPUs only (inferred from name/README focus - not an explicit README quote). Don't claim it is "fastest". |
| **SGLang**: LMSYS/UC Berkeley-origin engine; RadixAttention reuses KV cache across requests sharing a prefix; paper arXiv:2312.07104, submitted 12 Dec 2023; abstract claims up to **6.4x** throughput vs state-of-the-art systems (on their workloads) | Dec 2023; 6.4x | https://arxiv.org/abs/2312.07104 | high. Attribute the 6.4x. "Radix" tree detail is only named in the abstract. Hugging Face now recommends SGLang (below), a second independent confirmation that it is current. |
| **llama.cpp**: open-source, built on ggml, goal "LLM inference with minimal setup and state-of-the-art performance on a wide range of hardware - locally and in the cloud"; has `llama-server`-style OpenAI-compatible API server | checked 2026-12-13 | https://github.com/ggml-org/llama.cpp | high for description. README fetched did not mention GGUF or Apple Silicon; the GGUF file format is nonetheless used in repo file names (`convert_hf_to_gguf.py`). Say "लोकल" and keep GGUF as a label only. |
| **Ollama**: open-source tool to run open models locally (CLI, REST API on localhost:11434, macOS/Windows/Linux, Docker). Its README names llama.cpp as a supported backend | checked 2026-12-13 | https://github.com/ollama/ollama | high. Pitfall: repo also contains MLX code, so do not say "Ollama = only llama.cpp". Say "llama.cpp सारख्या इंजिनवर चालणारं सोपं अॅप". |
| **Hugging Face TGI is in maintenance mode.** Official docs: "text-generation-inference is now in maintenance mode. Going forward, we will accept pull requests for minor bug fixes, documentation improvements and lightweight maintenance tasks." They recommend vLLM, SGLang, and local engines like llama.cpp or MLX | docs checked 2026-12-13 | https://huggingface.co/docs/text-generation-inference/index | high (official). A blog claims status began 11 Dec 2025 and the GitHub repo was archived 21 Mar 2026 - single third-party, NOT verified; do not use dates. |
| TGI itself lists continuous batching, and Paged Attention (credited to vLLM) among features | qualitative | https://huggingface.co/docs/text-generation-inference/index | high. Shows PagedAttention spread beyond vLLM: a good "idea won" beat. |

### F. Metrics
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| **TTFT** = time from sending the query until the first token arrives; includes queuing, prefill and network latency | definition | https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html | high. |
| **ITL / TPOT** = average time between consecutive output tokens; "also known as time per output token (TPOT)"; ITL = (e2e_latency - TTFT) / (output tokens - 1) | formula | https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html | high. |
| **End-to-end latency** = TTFT + generation time | formula | same | high. |
| **Throughput (TPS, system)** = total output tokens / total time across all requests; **TPS per user** = output length / e2e latency (approaches 1/ITL) | formula | same | high. Key point: the engine's job is to push system throughput up without letting per-user speed collapse. |

### G. Optional: speculative decoding
| Claim | Number / date | Source URL | Notes |
|---|---|---|---|
| Speculative decoding: a faster approximation model drafts several tokens, the big model checks them in parallel; output distribution unchanged; no retraining/architecture change. Leviathan, Kalman, Matias (Google), arXiv 30 Nov 2022, ICML 2023 (Oral); reported **2x-3x** speedup on T5-XXL | 2-3x; Nov 2022 | https://arxiv.org/abs/2211.17192 | high. Only in one scene; "चेकिंग = वाचणं सोपं, लिहिणं कठीण" analogy. |
| NVIDIA TensorRT-LLM speculative decoding "up to 3.6x" (vendor claim, earlier research.md) | 3.6x | https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/ | high that NVIDIA said it; not re-fetched today. Attribute or skip. |

## Visual cues for Manim (not a script)
- **Decode loop:** tokens appear one by one; each arrow goes "weights (14 GB block) -> GPU" with a thick pipe. Counter: 14 GB / 3,350 GB/s.
- **KV cache bar:** one coloured slice per token (K blue + V orange); per-token label "~0.5 MB (7B)"; bar after 4096 tokens = "~2 GB".
- **Code snippets (tiny, real Python):** `kv = 2 * layers * hidden * bytes` ; `2*32*4096*2 = 524288` ; `print(524288*4096 / 1e9)` -> `2.147...`. Also `ceiling = 3350 / 14  # ~239 tokens/s`.
- **Static vs continuous:** 4 lanes with unequal bars; static = idle grey gaps until the longest ends; continuous = new request fills the gap each step.
- **Paging:** memory as a grid; old = big reserved rectangles with striped waste; vLLM = 16-token tiles + block-table dict `{0: 7, 1: 2, 2: 9}`.
- **Waste counter:** "६०-८०% वाया" -> "<४%".
- **Metrics:** timeline bar: [wait + prefill = TTFT] then tick marks (one per token = TPOT).

## Analogies (Indian everyday)
1. **KV cache = वही / नोटबुक.** Teacher asks next question; you don't re-read the whole textbook, you read your notes. (The notes hold each past word's K and V.) Notes grow one line per word = linear memory growth.
2. **Batching = भाजी-पोळी केंद्र / मेस किचन.** One cook with one big tawa makes 30 rotis at once instead of one at a time; the pan being heated (= weights loaded) is the fixed cost. Static batching = the whole thali order served only when the slowest order (a dosa-with-extras) is ready; continuous batching = every thali leaves the moment it's ready and the next order takes the empty tawa spot immediately. (Simpler variant: dabbawala-style - tiffin leaves as soon as it is packed, doesn't wait for the last dabba.)
3. **PagedAttention = लायब्ररी / गोडाऊनमध्ये जागा.** Old method: reserve a whole shelf of 2048 slots for each reader "just in case" although many read 100 pages; the empty shelf is wasted. New method: give small 16-page boxes on demand, any free spot, and keep a register (block table) saying "box 1 is at rack 7". Also matches the OS "paging" idea behind the real paper. Alternative for students: hostel mess seating - fixed table per batch vs any free seat.
4. **Decode memory-bound = चहाची टपरी.** The stove (compute) is fast, but the helper who fetches ingredients from the godown (memory) is the bottleneck; bring more cups per trip (batching) so each trip is not wasted. Good for "why batching helps".
5. (speculative decoding) **शिक्षक आणि विद्यार्थी:** a junior drafts 5 words of the answer; the senior checks all 5 together and corrects the first mistake.

## Hooks (Marathi, <=12 words)
1. ChatGPT ला एकाच वेळी लाखो लोक विचारतात, तरी उत्तर लगेच कसं?
2. AI ला प्रत्येक शब्दासाठी पूर्ण मॉडेल वाचावं लागतं. तरी वेग कसा?
3. GPU महाग नाही, तिची अर्धी जागा फुकट जाते, कशी?
(Alt number hook: "६०-८०% GPU मेमरी वाया जात होती!" - attributable to vLLM team's measurement of older systems, 2023.)

Retention triggers (research-only suggestions):
- Personal stakes: why Ollama/llama.cpp on a laptop slows with long chats (KV cache grows ~0.5 MB per token for a 7B model); why AI apps cost per token; why long prompts are costly.
- OST triggers: "६०-८०% मेमरी वाया!", "०.५ MB प्रत्येक शब्दाला", "२-४ पट वेग".
- Re-hooks: ~25% "पण वेग मेमरीमुळे अडतो, गणितामुळे नाही" (beat 3); ~55% "आणि इथे अर्धी मेमरी वाया जात होती" (before PagedAttention); ~80% "आता ही युक्ती सगळ्या इंजिनमध्ये आहे" (engines list, even TGI copied it).
- Long-form (8-12 min): "vLLM स्वतः चालवून बघा": run a small model with vLLM/llama.cpp, measure TTFT and tokens/s at batch 1 vs 32, compute KV size for Llama/Qwen with GQA, prefix caching, speculative decoding, disaggregated prefill/decode.

## Avoid / attribute list
- **Never say** "KV cache removes all O(n^2)": prefill attention stays quadratic in prompt length; the cache avoids recomputing past K/V in each decode step.
- **Do not state** 239 tokens/s (or 957) as real speed: it is a theoretical ceiling for batch 1; real systems differ. Label "जास्तीत जास्त".
- **Attribute:** vLLM's "14-24x vs HF" and "up to 3.5x vs TGI" (vLLM team, June 2023, A10G/A100-40GB, ShareGPT). "2-4x" (paper, vs FasterTransformer/Orca). Orca's 36.9x (own abstract, GPT-3 175B vs FasterTransformer). SGLang's 6.4x (own abstract). V1 "1.7x" (vLLM blog, vs V0). Speculative 2-3x (paper, T5-XXL); 3.6x (NVIDIA).
- **Do not claim** "vLLM is the fastest engine" or rank engines; benchmarks depend on model, GPU, workload, version. Third-party benchmark sites (e.g. markaicode TGI vs vLLM page) were not verified: do not cite.
- **Do not give TGI dates** (Dec 2025 maintenance, Mar 2026 archive) - only one non-official blog. Official wording: "maintenance mode".
- **Do not put vLLM version number or GitHub star count on screen** (0.35.0 / ~98.8k stars as of 2026-12-13; stale in weeks).
- **60-80% waste** is from 2023-era systems (before PagedAttention); today's systems mostly use paging, so say "आधी/जुन्या सिस्टीममध्ये".
- **"Open-sourced June 2023"**: blog dated 20 June 2023; PyPI 0.0.1 dated 19 June 2023. Don't over-specify the day.
- **Block size 16** is the paper's default; later versions/hardware may differ. Say "पेपरमध्ये".
- **Don't say** continuous batching was invented by vLLM (Orca, 2022 introduced iteration-level scheduling), nor that PagedAttention is vLLM-only (TGI docs list Paged Attention; TensorRT-LLM README fetched did not name it, so do not claim for TRT-LLM).
- **Two KV examples differ:** OPT-13B = 800 KB/token (paper), Llama-2-7B = 0.5 MB/token (our arithmetic on NVIDIA's numbers), LLaMA-13B 1.7 GB per sequence (launch blog). Show one worked example only, or label each with its model. Models using grouped-query attention have much smaller KV per token.
- Unverified / not fetched: Anyscale "23x continuous batching" claim (vendor blog, skip); exact GPU memory-wastage numbers in modern vLLM; Llama-2-7B config from HF (401).
- **Ollama vs llama.cpp:** Ollama is a wrapper/app that uses llama.cpp (README lists it); it is not "just" llama.cpp.
- Not an inference-engine fact: avoid saying ChatGPT/OpenAI uses vLLM or any named engine - not sourced.

## Sources
- NVIDIA, Mastering LLM Techniques: Inference Optimization: https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/
- NVIDIA H100 page: https://www.nvidia.com/en-us/data-center/h100/
- NVIDIA NIM LLM benchmarking metrics: https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html
- NVIDIA, TensorRT-LLM speculative decoding up to 3.6x: https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/
- Kwon et al., PagedAttention / vLLM (SOSP 2023): https://arxiv.org/abs/2309.06180 and https://arxiv.org/html/2309.06180
- vLLM launch blog, 20 June 2023: https://vllm.ai/blog/2023-06-20-vllm
- vLLM V1 alpha blog, 27 Jan 2025: https://vllm.ai/blog/2025-01-27-v1-alpha-release
- Red Hat on vLLM V1: https://developers.redhat.com/articles/2025/01/28/vllm-v1-a-major-upgrade-vllms-core-architecture
- vLLM PagedAttention design doc: https://docs.vllm.ai/en/latest/design/paged_attention/
- vLLM prefix caching doc: https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/
- vLLM GitHub: https://github.com/vllm-project/vllm ; PyPI: https://pypi.org/project/vllm/
- Orca (OSDI 2022): https://www.usenix.org/conference/osdi22/presentation/yu
- SGLang paper: https://arxiv.org/abs/2312.07104
- Speculative decoding paper (Leviathan et al.): https://arxiv.org/abs/2211.17192
- TensorRT-LLM: https://github.com/NVIDIA/TensorRT-LLM
- llama.cpp: https://github.com/ggml-org/llama.cpp ; Ollama: https://github.com/ollama/ollama
- Hugging Face TGI docs (maintenance mode): https://huggingface.co/docs/text-generation-inference/index
- Transformer paper: https://arxiv.org/abs/1706.03762
- Earlier in-repo research: `explainers/llm-inference-marathi/research.md`, `factcheck.md`
