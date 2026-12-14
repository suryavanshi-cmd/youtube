# शून्य ते AI — भाग ११: Quantization — AI मॉडेल लहान कसं होतं? #Shorts

## Facts used
- FP16/BF16 stores a number in 16 bits = 2 bytes; FP32 in 4 bytes; INT8 1 byte; INT4 half a byte (two packed per byte) — HF quantization concept guide.
- Weights-only memory for 7B parameters: FP32 28 GB, FP16 14 GB, INT8 7 GB, INT4 3.5 GB (own arithmetic; real checkpoints a bit larger due to scales and unquantized layers).
- Quantization maps floats to a small set of integer levels using a scale (and zero-point); 4-bit has 2^4 = 16 levels — HF concept guide.
- Worked example: scale 0.125, w=0.3782 → round(3.0256)=3 → 3×0.125=0.375 (own arithmetic). FP16 0x3C10 = 1.015625.
- Token-by-token generation is often memory-bandwidth-bound, so smaller weights often speed up inference — HF concept guide / LLM.int8 & GPTQ discussion.
- GPTQ quantizes GPT models to 3-4 bits per weight with negligible accuracy degradation for large models; lower bits lose more — Frantar et al. 2022 (arXiv 2210.17323).
- LLM.int8() runs 175B models in 8-bit without performance degradation — Dettmers et al. 2022 (arXiv 2208.07339).

## Sources
- https://huggingface.co/docs/transformers/quantization/concept_guide
- https://huggingface.co/docs/transformers/quantization/bitsandbytes
- https://arxiv.org/abs/2210.17323
- https://arxiv.org/abs/2208.07339
