# Fact-check: llm-inference-marathi

Checked 2026-12-10 against `explainers/llm-inference-marathi/research.md` and primary technical sources.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Hook | LLMs predict the next token rather than "thinking" and computing an entire reply in one step | ✅ | Transformer autoregressive token prediction (`https://arxiv.org/abs/1706.03762`, `https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`) | none |
| MacroZoom | Prompt travels to cloud GPU cluster running Transformer parameters to compute next-token probabilities | ✅ | Standard cloud LLM serving architecture (`https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`) | none |
| TokensAttention | Text splits into tokens (~0.75 words/token in English), self-attention weights relationships across tokens to pick the next token | ✅ | `https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them`, `https://arxiv.org/abs/1706.03762` | none |
| PrefillDecode | Inference splits into parallel Prefill (compute-bound, TTFT) and sequential Decode loop (1 token/step, memory-bandwidth-bound) with KV Cache reuse | ✅ | `https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/` | none |
| KVCacheFix | Without KV Cache, per-step attention recomputes grow quadratically `O(n²)`; reusing cached Keys/Values in VRAM reduces per-step decode compute to `O(n)` | ✅ | `https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`, `https://arxiv.org/abs/2309.06180` | none |
| LiveRace | KV Cache avoids quadratic slowdown and keeps streaming smooth | ✅ | Direct consequence of avoiding repeated K/V projections across generated tokens | none |
| BandwidthBottleneck | Decode speed is limited by GPU memory bandwidth moving model weights from VRAM (~90 GB/s DDR5 vs 3,350+ GB/s HBM) | ✅ | NVIDIA H100 HBM3 3,350 GB/s vs ~90 GB/s DDR5 and decode memory-bandwidth bound (`https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`) | none |
| Quantization | FP16 (16-bit) → INT4 (4-bit) shrinks weight memory by 4× (~140 GB → ~35 GB for 70B) | ✅ | 2 bytes → 0.5 bytes per parameter (`https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`). Visual stays conservative without claiming zero accuracy loss | none |
| CheatSheet | 4-part summary: Tokens (~0.75 words EN), Prefill (parallel/TTFT), KV Cache (O(n²)→O(n)), INT4 (4× less VRAM, bandwidth-bound) | ✅ | Matches verified facts above | none |

Verdict: PASS (0 ❌, 0 ⚠️). All technical claims and numbers match cited primary sources; ready for full build.
