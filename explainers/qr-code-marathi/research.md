# Research: QR code कसा काम करतो? (id: qr-code-marathi)

Checked: 2026-12-11. Channel: marathi_sense (cartoon, presenter Gappu). Target ≤60 s.

## 1. Core story (7 beats)
1. **Hook / problem:** फोनचा कॅमेरा एका चौकोनी चित्रातून पैसे पाठवतो. ते चित्र म्हणजे फक्त काळे-पांढरे ठिपके! 1994 मध्ये जपानमध्ये कारच्या पार्ट्सच्या ट्रॅकिंगसाठी बनले (Denso Wave, Masahiro Hara).
2. **Why it was needed:** जुना बारकोड फक्त ~20 अक्षरे साठवतो आणि एका दिशेने वाचावा लागतो. QR दोन दिशांत (रुंदी+उंची) माहिती ठेवतो, म्हणून जास्त डेटा आणि वेगाने वाचन.
3. **Pixels = bits:** QR म्हणजे चौकटींचा ग्रिड. प्रत्येक छोटा चौकोन (module) = काळा 1 / पांढरा 0. Version 1 = 21×21, Version 40 = 177×177. डेटा जितका जास्त, ग्रिड तितका मोठा.
4. **Three big squares:** तीन कोपऱ्यांतले मोठे चौकोन (finder patterns) कॅमेऱ्याला सांगतात "हा QR आहे, हा वर, हा कोन". त्यामुळे उलटा/तिरका धरला तरी स्कॅन होतो. त्यांचे काळा-पांढरा गुणोत्तर 1:1:3:1:1 हे छापील कागदांत सर्वात कमी आढळणारे म्हणून निवडले.
5. **Torn code still works:** Reed-Solomon error correction: मूळ डेटासोबत "बॅकअप" बाइट्स. 4 स्तर L/M/Q/H = ~7/15/25/30% पर्यंत हरवलेला भाग परत मिळवता येतो. म्हणून मध्ये लोगो टाकलेला, मळलेला QR चालतो.
6. **Camera reading steps:** शोधा (3 चौकोन) → सरळ करा → ठिपके 1/0 वाचा → mask काढा (8 mask patterns; मोठे काळे/पांढरे पट्टे टाळण्यासाठी) → चुका दुरुस्त करा → मजकूर/लिंक/UPI ID.
7. **India angle + payoff:** UPI QR मध्ये फक्त एक टेक्स्ट असतो (दुकानदाराचा UPI ID, नाव इ.), पैसे QR मधून जात नाहीत; तो फक्त पत्ता सांगतो. नोव्हेंबर 2026 मध्ये UPI वर 24.72 अब्ज व्यवहार (~दररोज 82.4 कोटी). Recap + callback: "चौकोनी चित्र म्हणजे ठिपक्यांत लिहिलेले पत्र."

## 2. Facts table
| Claim | Exact number/date | Source | Confidence |
|---|---|---|---|
| QR code invented at Denso (Denso Wave) to track car parts; announced 1994 | 1994; ~1.5 years of trial and error; Hara started with only one other team member | https://www.qrcode.com/en/history/ | high |
| IEEE Milestone: Denso completed QR development March 1994 | March 1994 | https://ethw.org/Milestones:QR_%28Quick_Response%29_Code,_1994 | high |
| Patent application date | 14 Mar 1994 (per Hara's paper, search summary) ; US patent expired 14 Mar 2015 (Wikipedia) | https://www.aist.go.jp/pdf/aist_e/synthesiology_e/vol12_no1/vol12_01_p19_p28.pdf ; https://en.wikipedia.org/wiki/QR_code | med (patent date via search summary, not opened in full) |
| Denso Wave holds patent but won't enforce it; spec public, free to use | policy from the start | https://www.qrcode.com/en/history/ ; https://en.wikipedia.org/wiki/QR_code | high |
| Traditional barcode holds ~20 alphanumeric chars; original QR ~7,000 digits; read >10x faster | ~20 vs ~7,000 | https://www.qrcode.com/en/history/ | high (vendor claim: attribute "Denso Wave च्या मते") |
| Finder pattern ratio 1:1:3:1:1 chosen as least common in printed materials (fliers, magazines, boxes) | 1:1:3:1:1 | https://www.qrcode.com/en/history/ | high |
| Three finder patterns in three corners (top-left, top-right, bottom-left) let scanner locate code, orientation, angle | 3 corners | https://en.wikipedia.org/wiki/QR_code | high |
| Version 1 = 21x21 modules; Version 40 = 177x177; +4 modules per side per version | 21 / 177 / +4 | https://www.qrcode.com/en/about/version.html ; https://en.wikipedia.org/wiki/QR_code | high (2 sources) |
| Max capacity at Version 40-L: numeric / alphanumeric / byte / kanji | 7,089 / 4,296 / 2,953 / 1,817 | https://en.wikipedia.org/wiki/QR_code | med (one source opened; qrcode.com table not readable) |
| Hara quoted "up to 7,087 digits" (differs from 7,089 above) | 7,087 | search summary of https://spectrum.ieee.org/how-a-board-game-and-skyscrapers-inspired-the-development-of-the-qr-code (not opened) | med. Disagree by 2: say "सुमारे ७,०००" |
| Error correction levels recover ~7% (L), ~15% (M), ~25% (Q), ~30% (H) of codewords | 7/15/25/30 | https://en.wikipedia.org/wiki/QR_code ; qrcode.com confirms M 15% and Q 25% in text: https://www.qrcode.com/en/about/error_correction.html | high |
| Error correction uses Reed-Solomon codes (extra redundant codewords) | Reed-Solomon, GF(2^8) | https://www.qrcode.com/en/about/error_correction.html ; https://en.wikipedia.org/wiki/QR_code | high |
| 8 mask patterns exist; purpose is easier scanning (avoid confusing patterns) | 8 | https://www.thonky.com/qr-code-tutorial/mask-patterns ; Wikipedia (masking concept) | high |
| Standards: AIM 1997, JIS 1999, ISO 2000 (ISO/IEC 18004) | 1997/1999/2000 | https://www.qrcode.com/en/history/ (ISO page returned 403, not verified directly) | med |
| UPI Nov 2026: 24.72 billion transactions, Rs 31.13 lakh crore; daily avg 824 million; +21% YoY volume, +18% value | Nov 2026 (published 1 Dec 2026) | https://inc42.com/buzz/upi-transactions-fall-2-9-mom-to-24-72-bn-in-november/ ; https://www.businesstoday.in/latest/trends/photo/upi-in-november-about-9500-payments-every-second-and-a-record-824-million-a-day-570538-2026-12-01 ; https://www.freepressjournal.in/business/upi-hits-record-824-million-daily-transactions-in-november | high on figures (reported from NPCI data; NPCI stats page itself did not render, so NPCI primary not directly verified) |
| ~9,500 payments/second (derived: 824M / 86,400) | ~9,500 | Business Today URL above (headline); my arithmetic matches | med (derived average; not a peak) |
| Oct 2026 was peak: 25.47 billion | Oct 2026 | https://inc42.com/buzz/upi-transactions-fall-2-9-mom-to-24-72-bn-in-november/ | med |

Not found (do not claim): a dated official NPCI count of QR codes / QR-merchants in India; share of UPI payments done via QR scan.

## 3. Hook angles (≤12 words, Marathi)
1. (number) "दररोज ८२ कोटी UPI पेमेंट्स, ठिपक्यांच्या चित्रातून!" 
2. (contradiction) "QR फाटला तरी स्कॅन होतो, कसा?"
3. (question) "या काळ्या-पांढऱ्या ठिपक्यांत पैशाचा पत्ता कसा लपतो?"

## 4. Visual ideas per beat
1. Phone scanning a chai-stall QR; counter_stat "२४.७२ अब्ज (नोव्हेंबर २०२६)"; timeline stamp 1994 + car part crate.
2. Comparison: barcode (one-direction lines, ~20 अक्षरे) vs QR (grid, ~७,००० अंक); arrows horizontal vs both axes.
3. Zoom into QR to show cells flipping 1/0; 21×21 vs 177×177 side-by-side scale (version 1 → 40 grows by 4 per side).
4. Highlight 3 corner squares in red; rotate QR upside-down, Gappu still reads; show 1:1:3:1:1 strip of bars.
5. Tear/scribble over QR; sliding bar L/M/Q/H = 7/15/25/30%; logo-in-centre example; analogy: "पुस्तकाच्या प्रत्येक पानावर बॅकअप ओळ".
6. Step pipeline icons: शोध → सरळ → वाच → mask काढ → दुरुस्त → मजकूर. Mask as checker pattern overlay.
7. UPI stat card; QR unfolds to text "upi://pay?..." (Latin text; no Devanagari in 3D). Recap list of 3 analogies.

## 5. Pitfalls
- "QR मध्ये पैसे/बँक माहिती असते" is false for UPI: QR holds payee address/details only; payment is done by the app. Don't claim exact UPI string contents beyond "payee ID" without a source (NPCI spec not fetched).
- Capacity: 7,089 vs 7,087 disagreement; also capacity depends on mode and error level (7,089 only for numeric at 40-L). Say "सुमारे ७,०००".
- Error-correction % is of codewords, not guaranteed visual area; damaging a finder pattern can still break scanning (Wikipedia). Don't say "३०% फाडा, चालेल" absolutely.
- Hara team size/anecdotes vary by source (one teammate per qrcode.com vs five named inventors on EPO award). Say "हारा यांनी छोट्या टीमसह".
- Do not claim Hara invented the 1D barcode idea from Go board unless sourced (IEEE Spectrum article not opened).
- "QR = Quick Response" is stated by Denso Wave (not fetched here); verify before using.
- Aim at "invented in Japan 1994", not "free patent": Denso Wave retains patents but doesn't enforce them.
- UPI figures are NPCI-reported via media; month-to-month fell 2.9% (Oct was peak). Don't say "वाढतच आहे" without noting 21% YoY slowest in ~5 years (Inc42/Business Today summaries).
- Vendor claims ("10x faster") attribute to Denso Wave.

## 6. Viral Curiosity & Retention Triggers
**Personal stakes:** Every UPI scan the viewer does daily uses this; 24.72 अब्ज व्यवहार/महिना. Practical next 12 months: fake/sticker-pasted QR scams (the QR only shows payee name; check the name before paying), and scanning unknown QRs for links. (Scam prevalence figure not sourced; state only the advice, not numbers.)
**OST/thumbnail triggers (≤4 words):** "फाटला तरी चालतो!" · "३ चौकोन, एक रहस्य" · "८२ कोटी स्कॅन/दिवस" (UPI txns/day, not scans; use "८२ कोटी पेमेंट्स!" for accuracy)
**Mid-video re-hooks:**
- ~25%: "पण फोन QR उलटा धरला तरी कसा ओळखतो?" -> three squares.
- ~55%: "आता QR फाडा... तरी चालतो! कारण त्यात लपलेला बॅकअप" -> Reed-Solomon.
- ~80%: "आणि UPI QR मध्ये पैसे असतात का? नाही!" -> it holds only the address, payment happens in the app.
**Long-form (8–12 min):** "QR मागचे गणित": Reed-Solomon with a hand-worked mini example, 8 masks and penalty scoring, how to build a QR by hand (Version 1), UPI payment flow from scan to bank, QR scam anatomy, dynamic vs static QR.
