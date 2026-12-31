PASS

# Fact-Check Report — `llm-quantization-marathi`

Re-verified after fixes against brief `sources` and independent web verification of `LLM.int8()` (arXiv:2208.07339), `QLoRA` (arXiv:2305.14314), `AWQ` (arXiv:2306.00978), Hugging Face quantization docs, and Llama-3 70B GGUF `Q4_K_M` benchmarks.

## Claim Verification Table

| Scene / Field | Claim | Verdict | Evidence URL | Suggested Marathi Fix |
|---|---|---|---|---|
| Metadata (`title`, `description`) & Scene 1 (`Hook` VO/OST) | 70B AI model takes 140 GB memory (FP16); raw INT4 weights = 35 GB | ✅ correct | https://huggingface.co/docs/transformers/quantization/concept_guide | — (70B × 2 bytes = 140 GB FP16; 70B × 0.5 bytes = 35 GB raw INT4) |
| Scene 1 (`Hook` `params.note`) | `"~35–42 GB मध्ये!"` | ✅ correct | https://github.com/ggml-org/llama.cpp | — (Accurately spans raw 4-bit weights ~35 GB through GGUF `Q4_K_M` ~42.5 GB) |
| Scene 2 (`Weights` `ost`, `params`) | 70B = `"70 अब्ज Weights"`, `"प्रत्येक नंबर = 16-bit Decimal"` | ✅ correct | https://huggingface.co/docs/transformers/quantization/overview | — (70 billion = 70 अब्ज; LLMs are typically served in FP16/BF16) |
| Scene 3 (`Analogy` VO, `params`) | RAW photo compression analogy; FP16 → INT4 is `4× हलकं` | ✅ correct | https://huggingface.co/docs/transformers/quantization/concept_guide | — |
| Scene 4 (`MemoryLadder` `ost`) | `"FP16 → INT4 (4× कमी)"` | ✅ correct | https://huggingface.co/docs/transformers/quantization/concept_guide | — (16-bit → 4-bit = 4× less; 140 GB → 35 GB) |
| Scene 4 (`MemoryLadder` VO, `params.bars`) | 70B LLM Raw Weights: FP32 = 280 GB, FP16 = 140 GB, INT8 = 70 GB, INT4 = 35 GB | ✅ correct | https://huggingface.co/docs/transformers/quantization/concept_guide | — (Exact decimal GB math for raw weights: 70B × 4 / 2 / 1 / 0.5 bytes) |
| Scene 5 (`ScaleBuckets` VO, `ost`, `params`) | Scale (S) + Zero-point (Z) map FP16 to INT4 (16 buckets); formats GGUF · AWQ · NF4 | ✅ correct | https://huggingface.co/docs/transformers/quantization/concept_guide · https://arxiv.org/abs/2305.14314 | — (2⁴ = 16 discrete levels; affine quantization uses Scale + Zero-point) |
| Scene 6 (`OutlierTrap` VO, `params`) | `0.1%` outliers up to `20×` larger; `99.9% = सामान्य Features`; naive rounding breaks AI | ✅ correct | https://arxiv.org/abs/2208.07339 | — (Accurately refers to emergent feature outliers in `LLM.int8()` up to 20× larger) |
| Scene 7 (`VipFix` VO, `params.right`) | `"AWQ ते 1% VIP weights जपतं, बाकी INT4 करतं!"`; `"AWQ (INT4)"` → `"1% VIP Safe"`, `"99% → INT4"`, `"~99% Quality!"` | ✅ correct | https://arxiv.org/abs/2306.00978 | — (Accurately describes AWQ protecting ~1% salient weights for INT4 quantization while retaining ~98–99% of FP16 quality on 70B models) |
| Scene 8 (`SpeedPayoff` VO, `ost`, `params`) | `4× कमी मेमरी`, `2–3× वेग`, `1–2% फरक`, `ऑफलाईन AI` | ✅ correct | https://arxiv.org/abs/2306.00978 | — (FP16→INT4 gives ~4× weight memory reduction, up to ~3× speedup in AWQ/TinyChat, and <1–2% accuracy drop on 70B models) |
| Scene 9 (`OutroLoop` VO, `params`) | GGUF · AWQ are quantization formats | ✅ correct | https://github.com/ggml-org/llama.cpp · https://arxiv.org/abs/2306.00978 | — |
| All scenes (`voiceover` vs `spoken_voiceover`) | Numeric alignment across all 9 scenes | ✅ correct | `brief.json` | — (All numbers match exactly: 140, 32/280/16/140/8/70/4/35, 16, 0.1%/20, 1%/4, 4×/2–3×/1–2%) |

## Summary
- **❌ Wrong:** 0
- **⚠️ Imprecise:** 0
- All 4 previously flagged items (Scene 1 `params.note`, Scene 4 `ost`, Scene 6 `params.items`, Scene 7 `voiceover`/`spoken_voiceover`/`params.right`) are verified fixed with exact `voiceover`/`spoken_voiceover` numeric alignment.

Verdict: PASS
