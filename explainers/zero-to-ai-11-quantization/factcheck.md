# Fact-check: zero-to-ai-11-quantization

Checked: 2026-12-10. Scope: `voiceover`, `ost`, visual `params`, `description`.
Brief sources: HF quantization concept guide, HF bitsandbytes doc, GPTQ (arXiv 2210.17323), LLM.int8() (arXiv 2208.07339).
Independent check: TheBloke/Llama-2-7B-GGUF file sizes (real 7B quantized files), IEEE 754 half-precision decoding by hand.
The brief has no `spoken_voiceover` fields. The numbers in the voiceover (सात बिलियन, चौदा, अठ्ठावीस, सात, साडेतीन, सोळा) match the params (7B, 14, 28, 7, 3.5, 16).

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook (VO) | AI मॉडेल डेटा सेंटरमधून लॅपटॉपवर कसं येतं? युक्ती: क्वांटायझेशन | ✅ | https://huggingface.co/TheBloke/Llama-2-7B-GGUF (a 7B model at 4-bit is about 4 GB, so it fits in laptop RAM) | None needed. It is fine because the video's example is a 7B model. Optional: frontier data-center models (hundreds of B) do not fit on a laptop even at 4-bit. |
| 2 | Weight (params) | bits `0011110000010000` = FP16 1.015625 | ✅ | Hand decode: sign 0, exponent 01111 (=15, bias 15 gives 2^0), mantissa 0000010000 = 16/1024 = 0.015625, so 1.015625. https://en.wikipedia.org/wiki/Half-precision_floating-point_format | None |
| 3 | Weight (ost/label) | एक weight = 16 bits = 2 Bytes (FP16) | ✅ | https://huggingface.co/docs/transformers/quantization/concept_guide | None |
| 4 | Weight (VO) | मॉडेल म्हणजे अब्जावधी वेट्स, म्हणजे दशांश आकडे | ✅ | GPTQ abstract (175B params): https://arxiv.org/abs/2210.17323 | None. "दशांश आकडे" is an acceptable plain-language word for floating-point numbers. |
| 5 | Size (VO/params) | 7B × 2 bytes ≈ 14 GB, weights only | ✅ | Arithmetic: 7×10^9 × 2 B = 14×10^9 B. The HF bitsandbytes doc says 8-bit halves memory. https://huggingface.co/docs/transformers/quantization/bitsandbytes | None. Note: this is 14 GB in decimal units (≈13 GiB). "सुमारे" already covers it. |
| 6 | Round (VO, ost, right title) | 4-bit मध्ये फक्त १६ पायऱ्या; प्रत्येक वेट जवळच्या पायरीवर | ✅ | Concept guide: "int4 can represent 16". https://huggingface.co/docs/transformers/quantization/concept_guide | None |
| 7 | Round (params) | 0.3782→0.375, -0.9121→-0.875, 0.0517→0.0 (INT4) | ✅ | With scale 0.125: 3.03→3, -7.30→-7, 0.41→0. All of these are inside the int4 range [-8,7]. | None |
| 8 | Scale (VO/code) | छोट्या गटासाठी एक स्केल; q×scale ≈ w; 3×0.125=0.375; चूक 0.0032 | ✅ | Per-group scales (GPTQ groups of 128). 0.3782−0.375 = 0.0032. https://huggingface.co/docs/transformers/quantization/concept_guide | None |
| 9 | Sizes (VO/bars) | 7B: FP32 28, FP16 14, INT8 7 GB | ✅ | Arithmetic (4/2/1 bytes per weight). Real Q8_0 file is 7.16 GB: https://huggingface.co/TheBloke/Llama-2-7B-GGUF | None |
| 10 | Sizes (VO/bar, ost "२८ → ३.५ GB") | INT4 = "फक्त साडेतीन" GB | ⚠️ | 3.5 GB is the ideal figure (exactly 4 bits per weight). The group scales that scene 5 itself introduces add overhead, and real 7B 4-bit files are 3.83 GB (Q4_0) and 4.08 GB (Q4_K_M, about 4.5 bpw): https://huggingface.co/TheBloke/Llama-2-7B-GGUF. The concept guide says "Each group costs extra storage for its scale." | VO: "…आठला सात, आणि चार बिटला फक्त साडेतीन — स्केलसह सुमारे चार जीबी!" Or keep the bar and change the bar title to `"7B मॉडेल: weights चा आकार (अंदाजे)"`. ost can stay "२८ → ~४ GB" or keep "२८ → ३.५ GB" if the "(अंदाजे)" label is added. |
| 11 | Speed (VO) | उत्तर लिहिताना मॉडेल मेमरीतून वेट्स वाचत राहतं; कमी डेटा म्हणजे अनेकदा जलद | ✅ | Concept guide: generation is memory-bound, and 4-bit moves a quarter of the data. "don't always run faster". https://huggingface.co/docs/transformers/quantization/concept_guide | None. The "अनेकदा" hedge is correct. |
| 12 | Speed (params) | FP16 "14 GB वाचा" vs INT4 "3.5 GB वाचा" (per token) | ✅ | Same source. A dense model reads all weights for each generated token. | None. Same ~4 GB caveat as #10. |
| 13 | Tradeoff (VO) | GPTQ सारख्या पद्धती ३-४ बिटवरही मोठ्या मॉडेलची अचूकता जवळपास टिकवतात | ✅ | GPTQ abstract: "3 or 4 bits per weight, with negligible accuracy degradation" (on large GPT models up to 175B). https://arxiv.org/abs/2210.17323 | None. "मोठ्या मॉडेलची" is the correct qualifier. |
| 14 | Tradeoff (params) | ४× लहान; अनेकदा जलद; लॅपटॉपवर चालतं; खूप कमी bits = जास्त नुकसान | ✅ | bitsandbytes doc: "4-bit reduces your memory-usage by 4x" (vs 16-bit). Concept guide: int4 loses more accuracy than int8. | None. Optional: "FP16 पेक्षा ४× लहान". |
| 15 | Recap (VO) + Recap point 2 + Speed ost | "कमी बिट्स, कमी मेमरी, जास्त वेग"; "कमी डेटा = जलद" | ⚠️ | This is stated without a hedge, but the scene 7 VO and the description correctly say "अनेकदा". Concept guide: "Weight-only methods save memory but don't always run faster, because dequantizing adds work to every matmul." https://huggingface.co/docs/transformers/quantization/concept_guide | VO: "थोडक्यात: कमी बिट्स, कमी मेमरी, आणि अनेकदा जास्त वेग. किंमत म्हणून, थोडीशी अचूकता." Recap point: `"कमी डेटा = अनेकदा जलद"`. Speed ost may stay short (the VO hedges it), or use `"कमी डेटा = जलद*"`. |
| 16 | Description | 7B ≈ 14 GB; 4-bit मध्ये 16 पायऱ्या + scale; 28 → 14 → 7 → 3.5 GB; अनेकदा जलद | ✅ / ⚠️ | Same as #5, #6, #10, #11 | "28 → 14 → 7 → ~3.5–4 GB" |
| 17 | Sources | Uses https sources: HF docs and arXiv primary papers (not only Wikipedia) | ✅ | Listed above | Optional: add https://huggingface.co/TheBloke/Llama-2-7B-GGUF as a real-world size reference. |

## Other notes (not counted)
- Size scene `ring: 0.7` has no factual meaning. Make sure it does not read as "70% of something" on screen.
- The ost values with Latin digits ("एक weight = 16 bits", "7B × 2 Bytes") contain no `5`, so the Kalam ऽ issue does not apply. Scene 6 ost already uses Devanagari digits (३.५).
- Marathi technical terms (पायरी = quantization level, स्केल, वेट्स, दशांश आकडे) are correct and consistent. No translation errors found.

## Summary
❌: 0. ⚠️: 2 (#10 the 3.5 GB figure is ideal, real files are ~3.8–4.1 GB; #15 "जास्त वेग" in the recap has no hedge). #16 repeats #10 and is not counted separately.

**Verdict: PASS** (no ❌, 2 ⚠️; applying the two Marathi fixes above is recommended before the final render)
