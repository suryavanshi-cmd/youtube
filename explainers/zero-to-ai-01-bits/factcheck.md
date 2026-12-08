# Fact-check: zero-to-ai-01-bits

Checked 2026-12-08. Brief sources are mostly Wikipedia, plus unicode.org. Independent checks below.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Switch | There are crores of tiny switches inside a computer | ✅ | Modern chips have tens of billions of transistors (92.2 B in GB202): https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review | none |
| Bit | 1 bit = 2 states | ✅ | definition | none |
| TwoBits | 2 bits give 4 combinations, and each extra bit doubles the count | ✅ | 2^n | none |
| Places | Place values are 1, 2, 4, 8 | ✅ | binary positional notation | none |
| Count | 4 bits give 0–15, which is 16 numbers | ✅ | 2^4 = 16 | none |
| Byte | 8 bits = 1 byte, which holds 0–255 (256 values) | ✅ | de facto standard (IEC 80000-13 octet) | none |
| Letter | 'A' = 65 = 01000001 | ✅ | ASCII; 64+1 = 65 | none |
| Marathi | क = 2325, ख = 2326 (Unicode) | ✅ | U+0915 = 2325, U+0916 = 2326: https://codepoints.net/U+0915 | none |
| Marathi (params.stats) | "भाषा: सगळ्या" (Unicode covers every language) | ⚠️ overstated | Unicode 17.0 has 172 scripts, and some scripts are still unencoded: https://blog.unicode.org/2025/09/unicode-170-release-announcement.html, https://www.unicode.org/standard/supported.html | stat → `{"icon":"globe","label":"लिपी","value":"१७०+"}` |
| Pixel | 1920×1080 = 20,73,600 pixels; R, G and B each 0–255 | ✅ | 1920×1080 = 2,073,600; 8-bit per channel is standard (HDR uses 10-bit, which is fine to omit) | none |
| Everything | Audio = wave height sampled as numbers; video = a sequence of pictures | ✅ | PCM sampling / frames | none |
| Sizes | KB ≈ 1,000, MB ≈ 10 lakh, GB ≈ 100 crore bytes | ✅ | SI prefixes; the "≈" covers the 1024 convention | none |

Not reachable for this check: https://www.unicode.org/charts/PDF/U0900.pdf (permission timeout). The code points were confirmed through codepoints.net instead.

Verdict: PASS (0 ❌, 1 ⚠️). The fix is recommended.

## Fixes applied
All ⚠️ items above applied in `factory/series/zero_to_ai.py`.
