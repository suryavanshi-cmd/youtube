# Research: zero-to-ai-08-lora (Fine-tuning & LoRA)

**Topic:** Fine-tuning आणि LoRA: पूर्ण मॉडेल न बदलता नवीन skill शिकवणं (शून्य ते AI — भाग ८)
**Strategy:** `hyper_retention_short` (fast 3–5s cuts, `≤2.5s` hook, open-loop curiosity bridges every 2nd scene, `theme.fx` 3D/hook punch, cue-synced micro-SFX, `mr-IN-Chirp3-HD-Orus`).

## Verified Primary Sources & Numbers
1. **LoRA: Low-Rank Adaptation of Large Language Models** — Edward J. Hu et al. (Microsoft, 2021): https://arxiv.org/abs/2106.09685
   - Freezes pretrained model weights (`W`) and injects trainable low-rank decomposition matrices (`A` and `B`, where `ΔW = B · A` with rank `r ≪ d`) into Transformer layers.
   - Compared to full fine-tuning of **GPT-3 175B** with Adam:
     - Reduces trainable parameters by **10,000×** (from ~175B down to ~18M–37M depending on rank/target modules; `< 0.1%` of parameters).
     - Reduces GPU memory requirement by **3×** (from ~1.2 TB VRAM down to ~350 GB for GPT-3 175B).
     - **Zero additional inference latency:** after training, `W' = W + B·A` merges directly back into the original weights, so serving speed is identical to the base model.
     - Matches or outperforms full fine-tuning quality on RoBERTa, DeBERTa, GPT-2, and GPT-3 benchmarks.
2. **QLoRA: Efficient Finetuning of Quantized LLMs** — Tim Dettmers et al. (2023): https://arxiv.org/abs/2305.14314
   - Combines 4-bit NormalFloat (`NF4`) quantized frozen base weights with LoRA adapters.
   - Enables fine-tuning a **65B parameter model** on a **single 48 GB GPU** (vs. >780 GB for 16-bit full fine-tuning) while preserving 16-bit task performance.

## Home Analogy (Simple Marathi)
- **Full Fine-Tuning** = अख्खं १००० पानांचं पुस्तक पुन्हा छापणं (प्रचंड खर्च आणि वेळ).
- **LoRA** = मूळ पुस्तक तसंच ठेवून फक्त २-३ छोट्या **स्टिकी नोट्स** (adapter) जोडणं — आणि काम झाल्यावर त्या थेट मुख्य पानात मिसळणं (झिरो स्लोडाऊन!).
