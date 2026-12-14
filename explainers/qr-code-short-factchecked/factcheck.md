# Fact-check: qr-code-short (brief.json)

Checked 2026-12-13. The brief's 3 sources were fetched, plus independent sources: php-qrcode terminology (based on ISO/IEC 18004) and TEC-IT's QR Code page. brief.json was not edited.

## Claims

| # | Scene / field | Claim | Verdict | Evidence URL | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook vo/ost | A QR code tells the phone a link or a payment | ✅ correct (a QR holds the text of a URL or UPI string) | https://www.keyence.com/ss/products/auto_id/codereader/basic_2d/qr.jsp | — |
| 2 | Name vo / params.text | QR = Quick Response = "झटपट उत्तर" | ✅ correct | https://www.jpo.go.jp/e/news/koho/innovation/01_qrcode_e.html | — |
| 3 | Name vo | Made in Japan in 1994 | ✅ correct | JPO page; https://www.tec-it.com/en/support/knowbase/symbologies/qrcode | — |
| 4 | Name params.by | "डेन्सो वेव्ह, जपान, १९९४" | ✅ acceptable. JPO says a DENSO CORPORATION division began the work and then moved it to DENSO WAVE. Keyence and TEC-IT credit DENSO WAVE. | JPO page; Keyence page | Optional, more exact: "— डेन्सो (आता डेन्सो वेव्ह), जपान, १९९४" |
| 5 | Bits vo | "प्रत्येक छोटा चौकोन म्हणजे एक बिट" | ⚠️ imprecise. Not every module is a data bit. The finder patterns, timing patterns, format and version info are fixed patterns that carry no data. Data modules are also XOR-masked, so a module's colour is the data bit XOR the mask bit, not the raw bit. | https://en.wikiversity.org/wiki/Reed%E2%80%93Solomon_codes_for_coders ; https://php-qrcode.readthedocs.io/en/main/Appendix/Terminology.html | "माहितीचा प्रत्येक छोटा चौकोन म्हणजे एक बिट." (or "बहुतेक छोटे चौकोन म्हणजे बिट्स.") Same fix for the description line "छोटे चौकोन = 0 आणि 1" and the Recap point "चौकोन = 0 आणि 1" ("माहितीचे चौकोन = 0 आणि 1") |
| 6 | Bits vo / params.label | "काळा = 1, पांढरा = 0" | ✅ correct per the spec convention (dark module = binary 1). See #5 for the masking caveat. | Wikiversity: "White modules represent 0 and black modules represent 1"; php-qrcode: dark module = binary one | — |
| 7 | Bits params.bits | "10110010" sample | ✅ illustrative only | — | — |
| 8 | Eyes vo/ost | 3 big squares in 3 corners; they tell where the code is and how it is turned | ✅ correct (position and orientation) | JPO page; Keyence page | Wording: "कॅमेऱ्याला कळतं" → "फोनला कळतं" (the decoder in the phone works it out, not the camera) |
| 9 | Eyes params.layers[2].sub; Ratio vo/text | Finder ratio dark:light:dark:light:dark = 1:1:3:1:1 | ✅ correct. The order and the wording "काळं : पांढरं : काळं : पांढरं : काळं" match the spec (7×7 dark, 5×5 light, 3×3 dark gives 1:1:3:1:1 across the centre). | JPO page ("ratio of 1:1:3:1:1"); Keyence ("rate of black and white modules is 1:1:3:1:1"); php-qrcode | — |
| 10 | Ratio vo | Such a pattern rarely appears in printed matter | ✅ correct (JPO: Hara chose the ratio least likely to appear in printed matter) | JPO page | — |
| 11 | Ratio params.by | "कुठल्याही दिशेने पाहिलं तरी तेच प्रमाण" | ✅ correct (JPO: "constant with respect to the reading direction"). Strictly this holds for a line through the centre. | JPO page | — |
| 12 | Scan vo / nodes | Steps: find the eyes, straighten, read the squares, decode to a link or payment | ✅ fair simplification (it leaves out unmasking and error correction) | Keyence page | Wording: "शून्य-एक बदलून" is unclear ("बदलून" means "changing/swapping"). Use "शून्य-एकचा अर्थ लावून" or "०-१ डीकोड करून". |
| 13 | Repair vo | "कोडमध्ये जादा राखीव माहिती असते" (redundancy) | ✅ correct (Reed–Solomon error correction) | Wikiversity | Wording: "राखीव" reads as "reserved". Use "जादा (दुरुस्तीसाठीची) माहिती" / "त्रुटी-दुरुस्ती माहिती". |
| 14 | Repair vo | "सुमारे तीस टक्के भाग खराब झाला तरी तो वाचता येतो" | ⚠️ imprecise. 30 % applies only to level H. Most generators default to L (7 %) or M (15 %), so most everyday codes recover far less. It also does not hold if a finder pattern is destroyed. The bar chart shows this correctly, but the voiceover generalises. | Keyence table L7/M15/Q25/H30; TEC-IT "up to 7% (Low) to 30% (High)" | "…त्यामुळे H पातळीच्या कोडचा सुमारे ३०% भाग खराब झाला तरी तो वाचता येतो." or "…३०% पर्यंत भाग खराब झाला तरी…" |
| 15 | Repair params.bars | L 7, M 15, Q 25, H 30 (%) | ✅ correct (these are approximate values) | Keyence; php-qrcode ("approximate error correction capability") | Title wording: "किती भाग खराब चालतो?" is ungrammatical. Use "किती भाग खराब झाला तरी चालतो?" |
| 16 | Size vo | The largest QR holds more than 7,000 digits | ✅ correct (version 40-L: 7,089 numeric; less at M, Q and H) | Keyence ("version 40 can contain up to 7089 numeric characters"); php-qrcode (40-L 7089, 40-H 3057) | — |
| 17 | Size params.value / label | 7089 + "अंक एका QR मध्ये" | ⚠️ imprecise on its own. The on-screen label reads as if every QR holds 7,089 digits. It is the maximum (version 40, level L). The voiceover qualifies it, but the screen text does not. | Same as #16 | Label: "अंक — सगळ्यात मोठ्या QR मध्ये" or "जास्तीत जास्त अंक" |
| 18 | Size params.sub | "१७७ × १७७ चौकोन" | ✅ correct (version 40 = 177×177 modules) | Keyence ("Largest symbol size 177 x 177 modules"); php-qrcode | — |
| 19 | Recap points[1] | "३ कोपरे = डोळे" | ✅ correct | JPO page | — |
| 20 | Recap vo | "राखीव माहिती म्हणजे सुरक्षा" | ⚠️ misleading. Error-correction redundancy gives damage tolerance, not security. A QR code has no built-in security, and fake UPI QR codes are a real scam, so "सुरक्षा" could give UPI viewers false comfort. | Wikiversity (error correction only) | "…आणि जादा माहिती म्हणजे खराब झाला तरी चालणारा कोड." or "…म्हणजे टिकाऊपणा." (points[2] is already correct) |
| 21 | Outro vo/params | Follow/subscribe CTA | n/a (not a factual claim) | — | Consistency: the button says "SUBSCRIBE" but the line says "फॉलो करा". Make both the same. |

## Points to watch (as requested)
- **Rounding:** "सात हजारांहून जास्त" for 7,089 is fine. "सुमारे तीस टक्के" is fine as a number, but see #14 on its scope.
- **Superlatives:** "सगळ्यात मोठ्या QR" is correct (version 40 is the largest). There are no "only/first" claims.
- **1:1:3:1:1 wording:** correct, in the right dark-first order (#9).
- **Error-correction %:** the values are correct. The voiceover over-generalises H to all codes (#14).
- **Black = 1, white = 0:** correct as the spec convention. "Every small square is a bit" is not (#5).

## Other Marathi wording notes
- "QR कोड कसा चालतो?" (OST) vs the title "कसा काम करतो?": both are fine.
- "डोळे" for finder patterns is a good metaphor. You could name the term once: "(फाइंडर पॅटर्न)".
- research.md says the video is "silent (no voiceover)" and voice.provider is "none", but every scene has a `voiceover` field. That text is presumably used only as captions. Check this is intended.

## Verdict
FAIL: 0 ❌ and 4 ⚠️ (the limit is 2). ⚠️ items:
1. #5 Bits: "प्रत्येक छोटा चौकोन म्हणजे एक बिट" → "माहितीचा प्रत्येक छोटा चौकोन म्हणजे एक बिट" (also fix the description and Recap "चौकोन = 0 आणि 1" → "माहितीचे चौकोन = 0 आणि 1").
2. #14 Repair vo: "सुमारे तीस टक्के भाग…" → "H पातळीच्या कोडचा सुमारे ३०% भाग खराब झाला तरी…"
3. #17 Size label: "अंक एका QR मध्ये" → "अंक — सगळ्यात मोठ्या QR मध्ये"
4. #20 Recap vo: "राखीव माहिती म्हणजे सुरक्षा" → "जादा माहिती म्हणजे खराब झाला तरी चालणारा कोड"

## Fixes applied (2026-12-13)
All 4 ⚠️ items and the 5 wording notes were applied to brief.json exactly as suggested above. Not re-checked by a second fact-check pass yet.
