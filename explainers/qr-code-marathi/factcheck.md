# Fact-check: qr-code-marathi (brief.json)

Checked: 2026-12-11. Scope: `title`, `description`, every scene's `voiceover`, `spoken_voiceover`, `ost` and `params.text` (9 scenes).
This replaces the earlier check of the draft. The draft's "Invented 1994" scene and its "दोन वह्या" analogy are gone, and the UPI QR line was already rewritten as that check suggested.

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook / Recap / title | "फाटलेला QR ही स्कॅन होतो!" (stated with no qualifier in the hook and again in the recap) | ⚠️ imprecise (hook exaggeration) | https://en.wikipedia.org/wiki/QR_code (Level H can in theory lose up to ~30% of codewords, and damage to a finder corner can stop a scan); https://www.qrcode.com/en/about/error_correction.html | Scene 7 adds the limit ("कोपरे शाबूत हवेत"), but the recap repeats the claim without it. Say how much damage it can take. Hook: "थोडा फाटलेला QR ही स्कॅन होतो!" Recap: "…म्हणूनच थोडा फाटलेला QR ही स्कॅन होतो!" The ost "फाटला तरी चालतो!" is fine as a headline. |
| 2 | UPI scale | In November, UPI averaged 82 crore transactions a day (VO, ost, params) | ✅ | https://inc42.com/buzz/upi-transactions-fall-2-9-mom-to-24-72-bn-in-november/ (824 mn/day, 24.72 bn for the month, NPCI); https://www.businesstoday.in/latest/trends/photo/upi-in-november-about-9500-payments-every-second-and-a-record-824-million-a-day-570538-2026-12-01; independent: https://www.punekarnews.in/upi-transactions-rise-21-to-24-72-billion-in-november-2026/ | None. 82.4 crore rounds correctly to ८२, and "सरासरी" is accurate. The script doesn't say "record", which is right: the month's total fell 2.9% from October. |
| 3 | Description | The UPI figures are for November 2026 and come from news reports based on NPCI data | ✅ | Same as #2; https://www.freepressjournal.in/business/upi-hits-record-824-million-daily-transactions-in-november | — |
| 4 | Dots are bits | Black = 1, white = 0 | ✅ | https://www.thonky.com/qr-code-tutorial/module-placement-matrix ("white pixels for 0, and black pixels for 1"); ISO/IEC 18004 (dark module = binary one) | — |
| 5 | Finder squares | The three corner squares work like a compass: they tell the scanner which way is up and at what angle the code sits | ✅ | https://ethw.org/Milestones:QR_%28Quick_Response%29_Code,_1994 ("helps determine the position, size, and slope"); https://en.wikipedia.org/wiki/QR_code (finder patterns orient the grid and correct perspective) | None. "होकायंत्र" is a fair analogy. |
| 6 | Sizes (ost/params) | A QR code ranges from 21×21 to 177×177 modules | ✅ | https://www.qrcode.com/en/about/version.html (Version 1 = 21×21, Version 40 = 177×177) | — |
| 7 | Sizes (VO) | A large QR code holds about 7,000 digits | ✅ | https://www.thonky.com/qr-code-tutorial/character-capacities (40-L: 7,089 numeric); https://en.wikipedia.org/wiki/QR_code | None. 7,089 is the level-L figure. At level H (the 30% level in scene 7) it is 3,057. The two claims sit in separate sentences, so this is acceptable. |
| 8 | Reed-Solomon | QR codes add Reed–Solomon check bytes, and a wiped-out part can be worked back out by calculation | ✅ | https://www.qrcode.com/en/about/error_correction.html (Reed–Solomon, byte-level, added to the data); https://en.wikipedia.org/wiki/QR_code | None. "तपासणी बाइट्स" is a correct plain-language term for RS codewords (8-bit). |
| 9 | Up to 30% | At the strongest level, the code still works with up to 30% lost, but the corners must be intact | ✅ | https://en.wikipedia.org/wiki/QR_code (H ≈ 30% of codewords; damage to a finder pattern can block a scan even within that limit); https://www.qrcode.com/en/about/error_correction.html | Optional: "सुमारे ३०% पर्यंत". The 30% counts codewords, not area, so it is a ceiling and not guaranteed. |
| 10 | UPI holds address | A UPI QR holds no money: just the name, the UPI address and sometimes the amount | ✅ | NPCI circular (pa and pn mandatory, am/tr for dynamic QR): https://www.npci.org.in/PDF/npci/upi/circular/2017/Circular18_BankCompliances_to_enbaleUPIMerchantecosystem_0.pdf; https://developers.google.com/pay/india/api/android/in-app-payments (pa, pn, mc, tr, am, cu) | None. Merchant QRs also carry a merchant code and a reference, so "फक्त" is a slight simplification, but the main point (no money, only the address) is right. **Add an NPCI or UPI-spec URL to `sources`: none of the current sources supports this scene.** |
| 11 | All | Numbers in `spoken_voiceover` match `voiceover` | ✅ | — | ८२ = ब्याऐंशी, १/० = एक/शून्य, ७,००० = सात हजार, ३०% = तीस टक्क्यांपर्यंत. The ost/params text "२१×२१ ते १७७×१७७" is not spoken. No mismatches. |

## Counts
✅ 10 · ⚠️ 1 · ❌ 0 · ❓ 0

## Sources audit (does each URL still back a claim the voiceover makes?)
- https://www.qrcode.com/en/history/: **no longer used.** It backed the 1994, Denso and Masahiro Hara claims, and that scene was cut. Remove it, or keep it only for the "Denso Wave" tag.
- https://ethw.org/Milestones:QR_%28Quick_Response%29_Code,_1994: still used, for the finder-pattern claim (#5) only. Its 1994 history content is no longer used.
- https://en.wikipedia.org/wiki/QR_code: used (#1, #5, #7, #8, #9). Every Wikipedia-backed claim also has a non-Wikipedia source.
- https://www.qrcode.com/en/about/version.html: used (#6).
- https://www.qrcode.com/en/about/error_correction.html: used (#1, #8, #9). The page's text names Reed–Solomon. The per-level percentages appear only in an image table.
- inc42, businesstoday, freepressjournal: used (#2, #3). The businesstoday and freepressjournal headlines say "record". The script does not repeat that word, and doesn't need to.
- Missing source: nothing in the list supports scene 8 (UPI QR contents). Add the NPCI circular above.

## Notes
- Orthography: in written Marathi the particle "ही" attaches to the word ("QRही"), and `spoken_voiceover` already has "क्यूआरही". Optional fix for the caption text: "फाटलेला QRही".
- Outside fact-check scope: `rights_confirmed` and `synthetic_media_reviewed` are now `true`, but the previous check had them `false`. Confirm that the owner set them, as `.claude/rules/explainer-briefs.md` requires.

**Verdict: PASS** (0 ❌, 1 ⚠️). Recommended: fix the absolute hook/recap claim (#1) and add an NPCI source for scene 8 before the final render.
