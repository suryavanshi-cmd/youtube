# Research: llm-inference-wide (16:9 Widescreen Long-Form Demo)

Checked 2026-12-10. Shares all verified technical sources and factual claims with `explainers/llm-inference-marathi/research.md` (`Transformer` autoregressive next-token prediction, `OpenAI` ~0.75 words/token heuristic, `NVIDIA` Prefill/TTFT + Decode memory-bandwidth bottleneck + `KV Cache` `O(n²)`→`O(n)` decode compute + `3,350 GB/s` H100 HBM3 vs `~90 GB/s` DDR5 + `FP16→INT4` 4× weight compression, and `vLLM` `PagedAttention` / `TensorRT-LLM` speculative decoding).

## Sources
- `https://arxiv.org/abs/1706.03762`
- `https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them`
- `https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/`
- `https://arxiv.org/abs/2309.06180`
- `https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/`
