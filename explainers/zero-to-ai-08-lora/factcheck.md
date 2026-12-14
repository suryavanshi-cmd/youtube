# Fact-check: zero-to-ai-08-lora

Checked 2026-12-10 against the brief's sources (LoRA, arXiv 2106.09685; QLoRA, arXiv 2305.14314), the full-text ar5iv versions of both papers, and one independent paper (Biderman et al. 2024, "LoRA Learns Less and Forgets Less", arXiv 2405.09673, TMLR).
The brief has no `spoken_voiceover` field, so the TTS reads `voiceover` as written. I checked every number in it: एकशे पंचाहत्तर = 175, चार हजार छण्णव = 4096, दोनशे छप्पन = 256, दहा हजार = 10,000, पासष्ट = 65, अठ्ठेचाळीस = 48. All match the visuals.

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook | Retraining the full model is very expensive, and LoRA is the fix | ✅ | https://arxiv.org/abs/2106.09685 (full fine-tuning of GPT-3 needs 1.2 TB VRAM) | Not needed. "पुन्हा शिकवणं" reads as further training, which is what fine-tuning is. |
| 2 | Weights | A model's knowledge sits in its weights, billions of numbers. Full fine-tuning changes all of them. | ✅ | https://arxiv.org/abs/2106.09685 ("full fine-tuning, which retrains all model parameters") | None |
| 3 | Problem | GPT-3 has 175 billion weights. Changing them all takes huge memory. | ✅ | https://arxiv.org/abs/2106.09685 (GPT-3 175B, 1.2 TB VRAM) | None |
| 4 | Problem / LowRank | LoRA freezes W and trains two small matrices A and B, so W′ = W + B·A | ✅ | https://ar5iv.labs.arxiv.org/html/2106.09685 (h = W0x + BAx, W0 frozen) | None. The α/r scaling factor is left out, which is fine for a Short. |
| 5 | Math | 4096×4096 = 1.68 crore. Rank 8 gives A+B = 65,536 numbers, so 256 times fewer | ✅ | Arithmetic: 4096² = 16,777,216 (1.68 crore), 2·8·4096 = 65,536, ratio 256 | None |
| 6 | Paper | On GPT-3, 10,000 times fewer trainable parameters | ✅ | https://arxiv.org/abs/2106.09685 (abstract) | None |
| 7 | Paper | GPU memory about 3 times lower | ✅ | https://arxiv.org/abs/2106.09685 (abstract). Full text: 1.2 TB → 350 GB | None |
| 8 | Paper | "LoRA paper, 2021" | ✅ | arXiv v1 submitted June 2021 (ICLR 2022) | None |
| 9 | Quality | The quality is the same as full fine-tuning, **or better** (stated with no conditions) | ⚠️ | The LoRA paper says "on-par or better" only on RoBERTa, DeBERTa, GPT-2 and GPT-3 benchmarks. An independent study, https://arxiv.org/abs/2405.09673, finds LoRA "substantially underperforms" full fine-tuning on code and math. The general claim goes beyond what the evidence shows. | voiceover: "आणि गुणवत्ता? मूळ पेपरच्या चाचण्यांत फुल फाइन-ट्यूनिंगइतकीच. उत्तर देताना वेळ वाढत नाही, आणि पॅच फक्त काही एमबीचा." On-screen point 1: "गुणवत्ता: बहुतेक कामांत Full FT इतकीच" |
| 10 | Quality | No delay when answering (inference) | ✅ | https://ar5iv.labs.arxiv.org/html/2106.09685 ("we do not introduce any additional latency during inference", after merging) | None |
| 11 | Quality | The patch is only a few MB | ✅ | GPT-3 at r=4 gives 35 MB. Adapters for 7B-class models are usually a few MB to tens of MB. | None |
| 12 | Quality (visual) | "GPT-3 पॅच: 350GB → 35MB" | ⚠️ | https://ar5iv.labs.arxiv.org/html/2106.09685: the **checkpoint** shrinks from 350 GB to 35 MB, with r=4 and only the query and value matrices adapted. The label suggests the patch itself was ever 350 GB. 350 GB is the full model copy. | Point 3: "GPT-3 फाइल: 350GB ऐवजी 35MB" |
| 13 | Adapters | One base model with many swappable patches (Marathi, law, code) | ✅ | https://ar5iv.labs.arxiv.org/html/2106.09685 ("switch between tasks … by only swapping the LoRA weights"). The domains are examples. | None |
| 14 | QLoRA | QLoRA compresses the base model to 4 bits | ✅ | https://arxiv.org/abs/2305.14314 ("frozen, 4-bit quantized pretrained language model", NF4) | None |
| 15 | QLoRA | A 65B model fine-tuned on a single 48 GB GPU | ✅ | https://arxiv.org/abs/2305.14314 (abstract) | None |
| 16 | QLoRA (chart + ost) | 16-bit full FT needs 780 GB, QLoRA needs 48 GB | ✅ | https://ar5iv.labs.arxiv.org/html/2305.14314 ("regular 16-bit finetuning of a LLaMA 65B … requires more than 780 GB"). The paper gives >780 GB and <48 GB, so both rounded values are on the cautious side. | None |
| 17 | Recap | Freeze the weights, train A and B, swap patches | ✅ | Same as rows 4 and 13 | None |
| 18 | Outro | Next episode: RAG | ✅ | `explainers/zero-to-ai-09-rag/` exists in the repo | None |
| 19 | description | 10,000 times fewer trainable parameters on GPT-3. QLoRA runs 65B on one 48 GB GPU. | ✅ | Both abstracts | None |

## Notes (no verdict)
- Math scene `sub` "1.68 कोटी → 65,536" uses Latin digits. This is fine if the template does not use the Kalam headline font. If it does, the "5" in 65,536 may look like ऽ, so check with a `still`.
- No `research.md` was checked here. The rule says every number in the script should appear there with a source.

**Verdict: PASS** (0 ❌, 2 ⚠️). Applying the two fixes for rows 9 and 12 is still recommended.
