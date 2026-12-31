# Fact-check: zero-to-ai-08-lora

Checked: 2026-12-27 · Brief: `explainers/zero-to-ai-08-lora/brief.json`
Scope: title, description, every scene's `voiceover`, `spoken_voiceover`, `ost`, and `params` against cited primary arXiv papers.

| # | Scene | Claim | Verdict | Evidence |
|---|---|---|---|---|
| 1 | Title, S1, S4, S8 | LoRA reduces trainable parameters by 10,000× on GPT-3 175B | ✅ | Hu et al. 2021 (`https://arxiv.org/abs/2106.09685`, Abstract): *"Compared to GPT-3 175B fine-tuned with Adam, LoRA can reduce the number of trainable parameters by 10,000 times and the GPU memory requirement by 3 times."* |
| 2 | S2 | Full fine-tuning GPT-3 175B uses ~1.2 TB VRAM vs ~350 GB with LoRA (3× less memory) | ✅ | Hu et al. 2021 (`https://arxiv.org/abs/2106.09685`, Section 5.1 / Table): 1.2 TB → 350 GB (~3× reduction). |
| 3 | S3, S5 | Pretrained weights `W` are frozen; LoRA trains two small low-rank matrices `A` and `B` (`ΔW = B · A`) | ✅ | Hu et al. 2021 (`https://arxiv.org/abs/2106.09685`, Section 4.1). Sticky-note analogy is clearly illustrative. |
| 4 | S5, S6, S8 | Merging `W' = W + B·A` after training adds zero inference latency (`0 ms overhead`) | ✅ | Hu et al. 2021 (`https://arxiv.org/abs/2106.09685`, Section 4.1): *"we can explicitly compute and store W = W0 + BA and perform inference as usual... introduces no additional latency."* |
| 5 | S7, S8 | QLoRA uses 4-bit NF4 quantization + LoRA to fine-tune a 65B model on a single 48 GB GPU (vs >780 GB 16-bit full fine-tune) while preserving 16-bit quality | ✅ | Dettmers et al. 2023 (`https://arxiv.org/abs/2305.14314`, Abstract & Introduction): *"reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance"* (vs >780 GB for 16-bit full fine-tuning). |
| 6 | S9 | Teases Part 9 (RAG) and loops seamlessly into Scene 1 | ✅ | Matches `factory/daily_queue.json` Part 09 (`zero-to-ai-09-rag`). |

**VERDICT: PASS** (0 ❌, 0 ⚠️). All numbers and technical claims verified against primary peer-reviewed papers.
