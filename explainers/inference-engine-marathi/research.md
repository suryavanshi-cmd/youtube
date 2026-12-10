# Inference engine — research notes

Angle: the model is a recipe (weights file); the inference engine is the kitchen that serves thousands of
orders on one expensive GPU. Different from `llm-inference-marathi` (which explains what one token costs):
this one is about the serving software (vLLM, TensorRT-LLM, llama.cpp, Ollama) and its four tricks.

## Facts used (with sources)
1. vLLM / PagedAttention splits each request's KV cache into fixed-size blocks, like OS virtual-memory pages,
   instead of reserving one big contiguous slot per request; older systems wasted memory to fragmentation and
   over-reservation. Throughput 2–4× vs state-of-the-art systems (FasterTransformer, Orca) at same latency.
   https://arxiv.org/abs/2309.06180
2. Continuous batching = iteration-level scheduling (Orca, OSDI 2022): finished requests leave the batch and
   new ones join each step, instead of the whole batch waiting for the longest answer.
   https://www.usenix.org/conference/osdi22/presentation/yu
   Anyscale: up to 23× throughput vs a naive HF Transformers baseline (bundles PagedAttention too, so we do not
   quote 23× as "batching alone").  https://www.anyscale.com/blog/continuous-batching-llm-inference
3. Speculative decoding: a small draft model proposes tokens, the big model verifies several in one pass.
   NVIDIA TensorRT-LLM: up to 3.6× throughput.
   https://developer.nvidia.com/blog/tensorrt-llm-speculative-decoding-boosts-inference-throughput-by-up-to-3-6x/
4. Quantization: FP16 = 2 bytes/weight, INT4 = 0.5 byte → 8B params ≈ 16 GB vs ≈ 4–5 GB (with overhead).
   llama.cpp runs GGUF-quantized models on laptop CPUs / Apple Silicon. https://github.com/ggml-org/llama.cpp
5. NVIDIA H100 has 80 GB HBM memory (SXM / PCIe). https://www.nvidia.com/en-in/data-center/h100/

## Not used (could not verify from a primary source)
- "vLLM 24× vs HF Transformers", "60–80 % KV memory wasted", "< 4 % waste" — secondary blogs only.
