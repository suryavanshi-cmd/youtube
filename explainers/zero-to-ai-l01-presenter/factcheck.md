# Fact-check: zero-to-ai-l01-bits-binary

Checked: 2026-12-14. Scope: `title`, `title_variants`, `description`, every scene's `voiceover`, `spoken_voiceover`, `ost`, `params`.
Method: each claim checked against the brief's `sources` plus at least one independent source, or recomputed by hand (arithmetic and encodings).

## Problems (fix these)

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | TwoPowN | "n bits असतील, तर दोनला दोनने n वेळा गुणायचं. दहा bits असतील तर 1024" | ❌ wrong | Arithmetic: if you start with 2 and multiply by 2 n times you get 2^(n+1), so 10 bits would give 2048, not 1024. The rule as worded contradicts its own example. | voiceover: "म्हणून नियम सोपा: n bits असतील, तर n वेळा दोन घेऊन ते एकमेकांशी गुणायचे: 2 × 2 × 2… दहा bits असतील तर — 1024 प्रकार!" · spoken: "म्हणून नियम सोपा: एन बिट्स असतील, तर एन वेळा दोन घेऊन ते एकमेकांशी गुणायचे: दोन गुणिले दोन गुणिले दोन… दहा बिट्स असतील तर — एक हजार चोवीस प्रकार!" |
| 2 | Leibniz | "1703 मध्ये गणितज्ञ Leibniz यांनी … हे छापलं" | ⚠️ imprecise | Leibniz wrote *Explication de l'Arithmétique Binaire* and sent it to the Académie in 1703. It was printed in 1705, in the Académie's volume dated 1703. He had already worked out binary in a 1679 manuscript. https://www.historyofinformation.com/detail.php?id=395 | voiceover: "ही कल्पना नवी नाही. 1703 मध्ये गणितज्ञ Leibniz यांनी फक्त 0 आणि 1 वापरून गणित कसं करायचं, हे एका लेखात मांडलं. म्हणजे computer येण्याच्या खूप आधी." · spoken: "… सतराशे तीन मध्ये गणितज्ञ लायबनिझ यांनी … हे एका लेखात मांडलं …". The ost "१७०३: Leibniz" can stay. |
| 3 | WhyByte | "आठच का? कारण एका byte मध्ये एक English अक्षर, किंवा एका रंगाचं प्रमाण नीट बसतं" | ⚠️ imprecise (wrong cause) | The 8-bit byte became the standard through IBM System/360 (1964). The reasons were 8-bit character codes (EBCDIC) and fitting two decimal (BCD) digits in one byte. 8 bits per colour channel came later and was a result of the 8-bit byte, not a reason for it. ASCII itself uses 7 bits. https://en.wikipedia.org/wiki/Byte (History section). Independent: https://www.ibm.com/history/system-360 | voiceover: "आठच का? 1964 च्या IBM System/360 पासून आठ bits चा byte standard झाला. आणि सोयीचं म्हणजे, एका byte मध्ये एक English अक्षर किंवा एका रंगाचं प्रमाण नीट बसतं. हे आपण Chapter 3 मध्ये बघू." · spoken: "आठच का? एकोणीसशे चौसष्टच्या आयबीएम सिस्टिम तीनशे साठ पासून आठ बिट्सचा बाइट स्टँडर्ड झाला. आणि सोयीचं म्हणजे, एका बाइटमध्ये एक इंग्लिश अक्षर किंवा एका रंगाचं प्रमाण नीट बसतं. हे आपण चॅप्टर तीन मध्ये बघू." (Add a pronunciation entry for IBM, or simply drop the history clause and say "सोयीचं म्हणजे…" only.) |
| 4 | INT4 | "तेच INT4 मध्ये, 4 bits वर — फक्त 3.5 GB! चार पट लहान" | ⚠️ imprecise | The arithmetic is right (7e9 × 0.5 byte = 3.5 GB) but it counts the weights only. Real 4-bit files also store scale factors, and some layers usually stay in higher precision, so a 7B 4-bit model is about 3.8–4.1 GB on disk. The FP16 figure of 14 GB is fine. https://huggingface.co/docs/optimum/concept_guides/quantization · Independent: https://huggingface.co/docs/transformers/main/en/quantization/overview | voiceover: "… तेच INT4 मध्ये, 4 bits वर — फक्त weights सुमारे 3.5 GB! जवळपास चार पट लहान. पण अचूकता थोडी कमी होऊ शकते." · spoken: "… तेच इंट चार मध्ये, चार बिट्सवर — फक्त वेट्स सुमारे साडेतीन जीबी! जवळपास चार पट लहान. …" · ost: "१४ GB → ~३.५ GB" |
| 5 | Ch1Recap | "chip मध्ये अब्जावधी बटणं, प्रत्येक बटण एक bit" | ⚠️ imprecise | A transistor is a switch, not a stored bit. An SRAM bit cell uses about 6 transistors, and most of a GPU's 92 billion transistors are logic, not storage. HowMany ("प्रत्येक बटण … फक्त 0 किंवा 1") is fine as a switch-state analogy. The recap goes further and claims button = bit. https://en.wikipedia.org/wiki/Static_random-access_memory | voiceover: "Chapter 1 चं सार: chip मध्ये अब्जावधी बटणं, प्रत्येक बटण फक्त चालू किंवा बंद, आणि दोनच levels, कारण ते noise मध्येही ओळखता येतात." · spoken: "चॅप्टर एक चं सार: चिपमध्ये अब्जावधी बटणं, प्रत्येक बटण फक्त चालू किंवा बंद, आणि दोनच लेव्हल्स, कारण ते नॉइजमध्येही ओळखता येतात." |
| 6 | TermsBitByte | "आधी आजचे चार शब्द ओळखून घेऊ" | ⚠️ imprecise (internal count) | The script then introduces five terms: Bit, Byte, Binary, Unicode and UTF-8. `lesson.key_terms` also has 5 entries. | voiceover/spoken: "आधी आजचे पाच शब्द ओळखून घेऊ." |
| 7 | Hook + title + Callback | "एका मराठी क ला 3 bytes लागतात" (stated without qualification) | ⚠️ imprecise (hook) | True only in UTF-8. It is 2 bytes in UTF-16 (used inside Windows and Java) and 1 byte in ISCII. UTF-8 is used by about 98% of websites, so the claim is fair once you name it. The UTF8 scene qualifies it, but the hook and title do not. https://en.wikipedia.org/wiki/UTF-8 · https://codepoints.net/U+0915 · Independent: https://w3techs.com/technologies/overview/character_encoding | Hook voiceover: "आजच्या internet वर, एका मराठी क ला 3 bytes लागतात, आणि English A ला फक्त 1! …" · spoken: "आजच्या इंटरनेटवर, एका मराठी क ला — तीन बाइट्स लागतात, आणि इंग्लिश ए ला फक्त एक! …" (Add `"internet": "इंटरनेट"` to pronunciation.) The title can stay: the description names UTF-8. |

Minor wording (not counted): KiB "ते दोनचं दहा वेळा गुणाकार" should read "ते दहा दोनांचा गुणाकार" (1024 = 2^10; the grammar "दोनचं" is also off). Spoken: "कारण ते दहा दोनांचा गुणाकार".

## Verified claims

| Scene | Claim | Verdict | Evidence |
|---|---|---|---|
| HowMany | RTX 5090 (GB202) ≈ 92 billion transistors | ✅ | Tom's Hardware spec table: 92.2 billion. https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review · TechPowerUp https://techpowerup.com/review/msi-geforce-rtx-5090-suprim/2.html |
| BitWord | bit = binary digit; Tukey credited, 1947; Shannon 1948 first printed use | ✅ | Shannon 1948 p.1 credits J. W. Tukey: https://www.dcs.gla.ac.uk/~wpc/grcs/shannon1948.pdf · https://wordorigins.org/big-list-entries/bit-byte |
| KiB | Separate names KiB/MiB/GiB agreed in 1998 | ✅ | NIST: IEC approved them December 1998 (published Jan 1999). https://www.physics.nist.gov/cgi-bin/cuu/Info/Units/binary.html |
| Ladder | KB 10^3, MB 10^6 (दहा लाख), GB 10^9 (शंभर कोटी), TB 10^12 (एक लाख कोटी) | ✅ | SI prefixes per NIST (above); Indian-numbering conversion checked |
| KBMyth | KB = 1000, KiB = 1024 (as standards) | ✅ | NIST (above); "काही ठिकाणी" in the KiB scene covers the JEDEC/Windows usage |
| TBMystery/TBSolved | 1 TB shows as ≈931 "GB" in Windows; 69 difference; Windows counts in GiB but labels GB | ✅ | 10^12 / 2^30 = 931.32. https://en.wikipedia.org/wiki/Binary_prefix |
| ASCII | First standard 1963, 7 bits, 128 codes, A = 65 | ✅ | ASA X3.4-1963. https://en.wikipedia.org/wiki/ASCII |
| A65 | 65 = 64 + 1 = 01000001 | ✅ | Arithmetic |
| Unicode | Covers most of the world's scripts; Devanagari has its own block | ✅ | U+0900–U+097F. https://www.unicode.org/charts/PDF/U0900.pdf |
| KaNumber | क = U+0915 = 2325 decimal, > 255 | ✅ | 0x915 = 2304 + 16 + 5 = 2325. https://codepoints.net/U+0915 |
| UTF8 | ASCII letters take 1 byte; every Devanagari code point takes 3 bytes | ✅ | U+0800–U+FFFF → 3 bytes in UTF-8. https://en.wikipedia.org/wiki/UTF-8 |
| KaBytes | क = E0 A4 95 = 24 bits; A = 8 bits | ✅ | Encoded by hand: 1110 0000 · 10 100100 · 10 010101. Matches codepoints.net |
| MarathiWord | मराठी = 5 code points (म र ा ठ ी) = 15 bytes | ✅ | U+092E U+0930 U+093E U+0920 U+0940, 3 bytes each |
| TwoBulbs | 00/01/10/11 = both off / right on / left on / both on | ✅ | The order matches the bit positions |
| Doubling, Pause2 | 2, 4, 8, 16, 32; 5 bits = 32 | ✅ | Arithmetic |
| TwoPowN (example) | 10 bits = 1024 | ✅ (see row 1 for the rule wording) | 2^10 |
| PlaceValue, Thirteen, Five | 8·4·2·1; 13 = 1101; 5 = 0101 | ✅ | Arithmetic |
| CountTo15 | 4 bits = 0–15 = 16 values; called a nibble | ✅ | https://en.wikipedia.org/wiki/Nibble |
| Loop2, Byte, Byte0to255, RecapQuiz | 8 bits = 1 byte = 256 values (0–255); byte is "almost everywhere" 8 bits today | ✅ | https://en.wikipedia.org/wiki/Byte |
| Transistor, Voltage, Noise, TenLevels | Transistor is an electrically controlled switch; high/low voltage; two levels resist noise better | ✅ (simplification) | https://en.wikipedia.org/wiki/Digital_electronics |
| Pixel | RGB, 1 byte per channel, 0–255 | ✅ (typical 24-bit images) | https://en.wikipedia.org/wiki/Color_depth |
| Colours | 24 bits → more than 1.67 crore colours | ✅ | 2^24 = 16,777,216 = 1 कोटी 67 लाख 77 हजार |
| Frame | 1920 × 1080 = 20,73,600 px; × 3 ≈ 62 लाख bytes ≈ 6.2 MB raw | ✅ | 6,220,800 bytes (decimal MB) |
| Sound | CD: 44,100 samples/s, 16 bits each | ✅ (per channel; stereo doubles it) | https://en.wikipedia.org/wiki/Compact_Disc_Digital_Audio |
| AIWeights | Models are huge sets of numeric weights; FP16 = 16 bits | ✅ | https://en.wikipedia.org/wiki/Half-precision_floating-point_format |
| INT4 | 7B × 2 bytes = 14 GB | ✅ | Arithmetic; HF quantization guide |
| Resolve1–3, Summary, Callback | Computer sees codes, not meaning; क = U+0915 → 3 bytes → 24 bits | ✅ | Same as above |

## spoken_voiceover vs voiceover numbers

All numbers match. Checked: ब्याण्णव (92), सतराशे तीन, एकोणीसशे सत्तेचाळीस/अठ्ठेचाळीस/अठ्ठ्याण्णव/त्रेसष्ट, एक हजार चोवीस,
नऊशे एकतीस / एकोणसत्तर, दोन हजार तीनशे पंचवीस, ई शून्य ए चार नऊ पाच, वीस लाख त्र्याहत्तर हजार सहाशे, बासष्ट लाख,
सहा पूर्णांक दोन, चव्वेचाळीस हजार शंभर, चौदा / साडेतीन, पासष्ट / चौसष्ट, दोनशे छप्पन्न / पंचावन्न. OST digits are Devanagari as required.

## Sources note
Several dates (ASCII 1963, Tukey 1947, CD audio) rest on Wikipedia in the brief. Each was cross-checked against a primary or
independent source: Shannon 1948 PDF, NIST, historyofinformation.com and Tom's Hardware. Consider adding
https://www.historyofinformation.com/detail.php?id=395 (Leibniz) to `sources`.

## Verdict
1 ❌ (TwoPowN rule wording), 6 ⚠️ (Leibniz "छापलं", WhyByte cause, INT4 size, Ch1Recap button=bit, "चार शब्द" count, unqualified hook).

**FAIL**: fix row 1, and fix at least 4 of the 6 ⚠️ rows (rows 2–5 recommended) to get down to 2 or fewer ⚠️, then re-check.

---

## Re-check 2026-12-14 (after fixes)

Re-read the whole brief (all 57 scenes, title, title_variants, description, sources, pronunciation), not only the patched scenes.

### Status of earlier findings

| # | Scene | Now in brief | Verdict | Evidence |
|---|---|---|---|---|
| 1 | TwoPowN | "n वेळा दोन घेऊन ते एकमेकांशी गुणायचे: 2 × 2 × 2… दहा bits असतील तर — 1024" (spoken matches) | ✅ fixed | 2^10 = 1024; the rule and the example now agree |
| 2 | Leibniz | "1703 मध्ये … हे एका लेखात मांडलं"; ost "१७०३: Leibniz"; timeline "१७०३ लायबनिझ: फक्त ० आणि १ चं गणित" | ✅ fixed | https://www.historyofinformation.com/detail.php?id=395 (now in `sources`) |
| 3 | WhyByte | "1964 च्या IBM System/360 पासून आठ bits चा byte standard झाला. आणि सोयीचं म्हणजे…" | ✅ fixed | https://www.ibm.com/history/system-360 · https://en.wikipedia.org/wiki/Byte. Pronunciation entries for IBM and System/360 have been added |
| 4 | INT4 | "फक्त weights सुमारे 3.5 GB! जवळपास चार पट लहान"; ost "१४ GB → ~३.५ GB" | ✅ fixed | https://huggingface.co/docs/optimum/concept_guides/quantization |
| 5 | Ch1Recap | "प्रत्येक बटण फक्त चालू किंवा बंद" (voiceover, spoken and node label) | ✅ fixed | https://en.wikipedia.org/wiki/Static_random-access_memory |
| 6 | TermsBitByte | "आधी आजचे पाच शब्द" | ✅ fixed | Five terms follow, matching `lesson.key_terms` (5) |
| 7 | Hook | "आजच्या internet वर, एका मराठी क ला 3 bytes…"; `internet` pronunciation added | ✅ fixed | https://en.wikipedia.org/wiki/UTF-8 · https://w3techs.com/technologies/overview/character_encoding. The title stays unqualified, but the description names UTF-8, which is acceptable for a title |
| minor | KiB | "कारण ते दहा दोनांचा गुणाकार" | ✅ fixed | 2^10 = 1024 |

### Newly re-checked claims (spot checks on scenes with numbers)

| Scene | Claim | Verdict | Evidence |
|---|---|---|---|
| Loop3 | "Marathi" (7 Latin letters) = 7 bytes vs "मराठी" = 15 bytes | ✅ | ASCII letters use 1 byte each in UTF-8; मराठी = 5 code points × 3 bytes |
| ASCII | 1963, 7 bits, 128, A = 65 | ✅ | https://en.wikipedia.org/wiki/ASCII |
| TBMystery / TBSolved | 931 GB, 69 GB "missing", "अनेक Windows आवृत्त्यांत" | ✅ | 10^12 / 2^30 = 931.3 |
| HowMany | ~92 billion transistors, RTX 5090 | ✅ | Tom's Hardware (in `sources`) |
| spoken vs voiceover | All numbers in the patched scenes match: तीन/एक (Hook), पाच (TermsBitByte), सतराशे तीन, एकोणीसशे चौसष्ट, एक हजार चोवीस, साडेतीन/चौदा | ✅ | Read side by side |

### Remaining notes (not counted: style or render, not fact)

- **TwoPowN ost** "n bits = 2ⁿ प्रकार" uses a Latin 2. That breaks the brief rule of Devanagari digits in `ost`, though only Latin 5 is known to render wrongly. Suggested: ost "n bits = २ⁿ प्रकार" (the `params.title` already uses २ⁿ).
- **Latin "5" outside ost**: KaBytes label "'क' = E0 • A4 • 95" and KaNumber bar label "'क' = U+0915" contain a Latin 5. If these templates use the Kalam font, the 5 may look like ऽ. These are hex values, so they must stay Latin. Check a `still` of KaBytes, KaNumber, UTF8 and Resolve2 rather than changing the text.
- **Summary "बटण म्हणजे bit"** and **Callback/Resolve2 "चोवीस बटणं"** are still teaching analogies (bit = one on/off lamp, as set up in TermsBitByte). They are acceptable as analogies, unlike the old Ch1Recap claim about chip transistors. If you want them tighter, use Summary voiceover: "आजचं सार तीन चित्रांत: एक चालू-बंद दिवा म्हणजे एक bit. दिव्यांची रांग म्हणजे binary मोजणी. आणि हजेरी क्रमांकासारखी code ची यादी म्हणजे अक्षरं, रंग आणि आवाज." Optional.

### Verdict (re-check 2026-12-14)
0 ❌, 0 ⚠️. All 7 earlier findings and the minor KiB wording are fixed. The remaining notes are about style and rendering, not facts.

**PASS**
