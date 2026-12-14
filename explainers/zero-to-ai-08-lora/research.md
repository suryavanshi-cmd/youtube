# शून्य ते AI — भाग ८: LoRA — AI ला स्वस्तात कसं शिकवायचं? (६० सेकंदात) #Shorts

## Facts used
- LoRA freezes the pretrained weights and injects trainable rank-decomposition matrices; output = W x + B A x — Hu et al. 2021 (arXiv 2106.09685).
- For GPT-3 175B, LoRA reduces trainable parameters by 10,000x and GPU memory requirement by about 3x vs full fine-tuning — same paper.
- LoRA performs on-par or better than full fine-tuning (in the paper's tests) on RoBERTa, DeBERTa, GPT-2, GPT-3, with no additional inference latency — same paper.
- GPT-3 checkpoint size reduced from 350GB to 35MB with LoRA (r=4, q and v only) — same paper, section 4.2.
- Own arithmetic: a 4096x4096 matrix has 16,777,216 values; rank-8 A (8x4096) + B (4096x8) = 65,536 values → 256x fewer.
- QLoRA fine-tunes a 65B model on a single 48GB GPU (vs >780GB for 16-bit full fine-tuning) using 4-bit NF4 base weights — Dettmers et al. 2023 (arXiv 2305.14314).

## Sources
- https://arxiv.org/abs/2106.09685
- https://arxiv.org/abs/2305.14314
