# Research: शून्य ते AI — Lesson 1: 0 आणि 1 (Bits, Bytes, Binary)
Format: 12–15 min long-form lesson, audience 11th–12th / college beginners. Facts checked 2026-12-14 (web pages via stored copies; arithmetic and UTF-8 bytes computed locally with Python 3).
Reuses verified items from `explainers/zero-to-ai-01-bits/factcheck.md` (2026-12-08).

## 1. Core story (8 beats = 8 chapters; each can split into 2 scenes)
1. **Opening misconception.** "Computer अक्षरं/चित्रं/आवाज समजतो" — खरं तर त्याला फक्त चालू/बंद (voltage high/low) कळतं. मग "A", "क", फोटो, गाणं हे सगळं कसं?
2. **Why two states.** Transistor = electrically controlled switch. दोन वेगळे voltage level (high = 1, low = 0). Noise आला तरी "हा high की low" ओळखता येतो; 10 level ठेवले तर थोड्या noise ने चूक होईल. Leibniz (1703) ने binary गणित आधीच मांडलं; "bit" = binary digit (Tukey, 1947 memo; Shannon 1948).
3. **Bit and binary counting.** 1 bit = 2 options. 2 bits = 4, 3 bits = 8, n bits = 2^n. Place values 1,2,4,8,16… (दिव्यांचे/बटणांचे row). 0–15 in 4 bits (nibble). 5 = 0101, 13 = 1101.
4. **Byte.** 8 bits = 1 byte = 2^8 = 256 values (0–255). Byte का? एक अक्षर / एक रंग-channel बसण्याइतकं. KB/MB/GB ladder (decimal SI), मग KiB/MiB/GiB (1024) आणि "1 TB drive = ~931 GB" चं रहस्य.
5. **Text.** ASCII: 7-bit, 128 codes, 'A' = 65 = 01000001. पण मराठी? Unicode: प्रत्येक अक्षराला एक नंबर (क = U+0915 = 2325). UTF-8 मध्ये क = 3 bytes (E0 A4 95). "मराठी" = 5 code points = 15 bytes. English अक्षर 1 byte, मराठी 3 bytes.
6. **Pictures and sound.** Pixel = 3 numbers (R,G,B, प्रत्येक 0–255 = 3 bytes). 1920×1080 = 20,73,600 pixels = 62,20,800 bytes (~6.2 MB) per raw frame. Sound: प्रति सेकंद 44,100 वेळा लाटेची उंची मोजतात, प्रत्येक 16 bit (CD).
7. **AI tie-in.** AI model = कोट्यवधी "weights" = संख्या, bits म्हणून साठवलेल्या. FP16 = 16 bits/number; INT4 = 4 bits/number → 4x लहान (मोजणी). WhatsApp message/फोटो पण bits.
8. **Recap + quiz.** 3-question quiz, पुढचा भाग: संगणक आकडे कसे जोडतो (logic gates) / किंवा Lesson 2 teaser.

## 2. Facts table
| # | Claim | Exact number/date | Source | Conf. |
|---|---|---|---|---|
| 1 | Logic gates are built from electrically controlled switches, usually transistors | n/a | https://en.wikipedia.org/wiki/Digital_electronics | high |
| 2 | Digital signal uses two voltage levels (high/low) mapped to 1/0 | n/a | https://en.wikipedia.org/wiki/Digital_electronics ; https://en.wikipedia.org/wiki/Binary_number | high |
| 3 | Digital signals resist noise: 1/0 can be reconstructed without error if noise doesn't stop you identifying each | n/a | https://en.wikipedia.org/wiki/Digital_electronics ; Binary_number page cites "noise immunity in physical implementation" | high (concept); the page does not give numeric noise margins, so show no voltage numbers |
| 4 | Modern chips have tens of billions of transistors (RTX 5090 GB202: 92.2 billion) | 92.2 B | https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review (from earlier factcheck) | high |
| 5 | Leibniz published binary arithmetic "Explication de l'Arithmétique Binaire" | 1703 | https://en.wikipedia.org/wiki/Binary_number | high |
| 6 | Word "bit" credited to John W. Tukey (Bell Labs memo, 9 Jan 1947 contracting "binary digit"); Shannon first used it in print in 1948 | 1947 / 1948 | https://en.wikipedia.org/wiki/Bit | high |
| 7 | Shannon's paper "A Mathematical Theory of Communication" | 1948 | https://www.dcs.gla.ac.uk/~wpc/grcs/shannon1948.pdf (primary, listed in search; not opened) ; Wikipedia Bit page | med (primary PDF not opened) |
| 8 | n bits give 2^n combos; 8 bits = 256 values (0–255); 4 bits = 16 | 2^8 = 256 | https://en.wikipedia.org/wiki/Binary_number ; math; factcheck 2026-12-08 | high |
| 9 | 1 byte = 8 bits (de facto) | 8 | https://en.wikipedia.org/wiki/Byte (from earlier brief) | high |
| 10 | SI kilo = 1000; IEC binary prefixes kibi/mebi/gibi = 2^10 / 2^20 / 2^30 = 1,024 / 1,048,576 / 1,073,741,824 | IEC approved Dec 1998 (IEC 60027-2 amendment 2, pub. Jan 1999) | https://www.physics.nist.gov/cgi-bin/cuu/Info/Units/binary.html | high |
| 11 | Windows still shows "GB" for binary multiples; a "1 TB" marketed drive may show 931 GB; "300 GB" shows 279.4 GB | 931 GB | https://en.wikipedia.org/wiki/Binary_prefix | high |
| 12 | Math check: 10^12 / 2^30 = 931.32 | 931.3 | computed locally 2026-12-14 (Python) | high |
| 13 | macOS (and Ubuntu/Debian) use decimal for GB/MB in disk sizes | n/a | https://en.wikipedia.org/wiki/Binary_prefix | high (not "current-version" verified) |
| 14 | ASCII: 7-bit, 128 code points, 33 control + 95 printable; 'A' = 65; first standard ASA X3.4-1963 | 128 / 65 / 1963 | https://en.wikipedia.org/wiki/ASCII | high |
| 15 | 65 = 64+1 = 01000001 | n/a | math | high |
| 16 | UTF-8 bytes per code point: U+0000–007F 1; U+0080–07FF 2; U+0800–FFFF 3; U+10000+ 4. First 128 identical to ASCII | n/a | https://en.wikipedia.org/wiki/UTF-8 | high |
| 17 | UTF-8 used by 98.9% of surveyed websites (W3Techs, Jan 2026) | 98.9% | https://en.wikipedia.org/wiki/UTF-8 | med (secondary citing W3Techs) |
| 18 | Devanagari block is U+0900–U+097F | n/a | https://www.unicode.org/charts/PDF/U0900.pdf (chart; permission-timeout earlier) ; https://en.wikipedia.org/wiki/Devanagari_(Unicode_block) | high |
| 19 | क = U+0915 = 2325; UTF-8 = E0 A4 95 (3 bytes) | 3 bytes | codepoints.net/U+0915 (earlier factcheck) ; bytes computed locally with Python 2026-12-14 | high |
| 20 | अ = U+0905, UTF-8 E0 A4 85; म U+092E E0 A4 AE; ₹ U+20B9 E2 82 B9 (3 bytes); 😀 U+1F600 F0 9F 98 80 (4 bytes) | as listed | computed locally (Python 3) | high |
| 21 | "मराठी" = 5 code points (म र ा ठ ी) = 15 bytes in UTF-8 | 5 / 15 | computed locally | high. Note: visually 3 "letters" (म, रा, ठी) but 5 code points; good teaching point |
| 22 | 24-bit colour = 8 bits each R,G,B; 2^24 = 16,777,216 colours; = 3 bytes/pixel | 16,777,216 | https://en.wikipedia.org/wiki/Color_depth | high |
| 23 | 1920×1080 = 20,73,600 pixels; x3 bytes = 62,20,800 bytes (~6.2 MB) per raw 8-bit frame; at 24 frames/s ≈ 149 MB/s raw | 6,220,800 B | arithmetic (computed locally); pixel count in factcheck | high (raw, uncompressed; real video is compressed) |
| 24 | CD audio: 44,100 Hz, 16-bit signed, 2 channels (stereo), up to 74 min originally | 44.1 kHz / 16 / 2 | https://en.wikipedia.org/wiki/Compact_Disc_Digital_Audio | high |
| 25 | CD data rate = 44,100 x 16 x 2 = 1,411,200 bits/s; one minute ≈ 10.6 MB | 1,411,200 | arithmetic, computed locally | high |
| 26 | FP16 (binary16): 16 bits = 1 sign + 5 exponent + 10 stored significand bits; max finite 65504; ML hardware uses it | 16 bits | https://en.wikipedia.org/wiki/Half-precision_floating-point_format | high |
| 27 | Quantization represents weights with low-precision types like int8 instead of float32; fewer bits = less memory | 32 -> 8 bits | https://huggingface.co/docs/optimum/concept_guides/quantization | high |
| 28 | Illustration: a 7-billion-parameter model = 14 GB at 16-bit, 3.5 GB at 4-bit (weights only, ignores overhead) | 14 / 3.5 GB | arithmetic: 7e9 x 2 B, 7e9 x 0.5 B; "7B" is a hypothetical example, label as "उदाहरण" | high (math), med (as real-world: real files add scales/overhead) |

Not verified / avoid: exact transistor voltage values (e.g. 0 V / 1 V; vary by chip); INT4 quality loss numbers; Windows 11 current behaviour screenshot (not re-tested; cite the Wikipedia statement only).

## 3. Opening misconception (pick ONE)
**"Computer ला अक्षरं, फोटो आणि गाणी थेट समजतात."** Strongest because the whole lesson answers it, it is visibly false once you show the video's own captions are just numbers, and it hits at hook time. Reveal: he understands only high/low voltage; everything is an agreed code (a number table).

Other misconceptions (use as mid-lesson corrections):
- "1 KB म्हणजे नेहमी 1024 bytes." Truth: SI kilo = 1000; 1024 is KiB (IEC 1998). OS and vendors differ (fact 10, 11).
- "मराठी अक्षर = 1 byte." Truth: 3 bytes in UTF-8 (facts 19-21); a message in Marathi is bigger than English one of the same visual length.
- "More bits = always better quality." Truth: bits set precision/range, but source, compression, display matter. 24-bit colour beyond what screens/eyes show is wasted; INT4 AI models are smaller but can lose accuracy. Do not claim exact quality loss.
- "Binary is just a computer's choice, could be decimal." Truth: decimal hardware is possible but two levels are the most noise-robust and simple to build (fact 3). Don't say decimal computers never existed (not verified).

## 4. Hook angles (Marathi, ≤ 12 words)
1. Surprising number: "एका मराठी अक्षराला ३ बाइट्स, English ला फक्त १!"
2. Contradiction: "१ टीबी ड्राइव्ह घेतली, पण विंडोज दाखवतं ९३१!"
3. Direct question: "संगणकाला 'क' कसा कळतो? त्याला तर फक्त ० आणि १ कळतं."

## 5. Pause-question ideas (answer shown after pause)
1. After beat 3: "५ बिट्स असतील तर किती वेगळ्या combinations?" -> 2^5 = 32.
2. After beat 3: "बायनरी 1101 म्हणजे दशमान्यात किती?" -> 8+4+0+1 = 13.
3. After beat 4: "१ टीबी (१०^१२ bytes) ड्राइव्ह Windows मध्ये किती दिसेल?" -> ~931 (GiB, labelled GB), because 10^12 / 2^30 = 931.3.
4. After beat 5: "'A' = 65 तर 'B' किती?" -> 66 (ASCII is sequential; 'B' = 66 = 01000010). Alternate: "'मराठी' शब्द UTF-8 मध्ये किती bytes?" -> 15.

## 6. Three-question recap quiz (with answers)
1. 8 bits मध्ये किती वेगळी values साठवता येतात? -> 256 (0 ते 255).
2. Unicode मध्ये 'क' चा नंबर आणि UTF-8 मध्ये किती bytes? -> U+0915 (2325); 3 bytes.
3. कुठला खरं? (a) computer ला अक्षरं थेट कळतात (b) प्रत्येक अक्षराला एक नंबर दिलेला असतो आणि तो bits मध्ये साठवतात. -> (b).

## 7. Visual ideas per beat
1. Reel of text/photo/song morphing into rows of 0 and 1; "समजतो? ❌" stamp (use drawn icon, not emoji font). Split screen: what we see vs what chip sees.
2. Cartoon switch ON/OFF; a voltage graph with two bands (high/low) and wobbly noise line that still stays in its band; contrast with a 10-level ladder where noise crosses a band. Timeline: 1703 Leibniz -> 1947 Tukey -> 1948 Shannon. Counter of "92.2 अब्ज transistors" (fact 4).
3. A row of 4 bulbs with place-value labels 8 4 2 1; viewer toggles to reach 13; "each bit doubles" bar chart 2,4,8,16,32…
4. 8 bulbs = byte, 256 grid of squares. Ladder KB/MB/GB bars. 1 TB drive animation: 10^12 bytes poured into GiB buckets -> shows 931. Table decimal vs binary side-by-side.
5. Table: A=65=01000001. Then क -> U+0915 -> 11100000 10100100 10010101 (3 byte blocks, E0 A4 95). "मराठी" with 5 chips (म र ा ठ ी) -> 15 byte blocks. Compare English "Hi" = 2 bytes.
6. Zoom into photo -> pixels -> one pixel's (R,G,B) numbers; 1920×1080 grid callout "20,73,600 pixels x 3 = 62,20,800 bytes". Wave with sampled dots, 44,100 per second counter.
7. Matrix of numbers inside "AI brain"; each number as 16 bulbs vs 4 bulbs; bar compare 14 GB vs 3.5 GB (example 7B model). WhatsApp bubble "नमस्कार" -> UTF-8 bytes.
8. Recap card with 3 analogies (switch, bulbs row, code table), quiz timer cards.

## 8. Pitfalls
- Do not say Windows "wrongly" reports; it uses GB for 2^30 (a GiB). Marketers use SI. Neither is a lie. Do not state that Windows 11 does X without testing; cite Wikipedia and say "अनेक Windows आवृत्त्यांत".
- "1 byte = 8 bits" is the universal modern convention, but historically byte size varied; say "आज" 8 bits.
- ASCII is 7-bit (128), not 8; "extended ASCII" is a loose term, avoid.
- UTF-8 vs Unicode: Unicode assigns the number (code point); UTF-8 encodes it into bytes. Do not mix. UTF-16/32 also exist (not covered).
- Marathi "letter" vs code points: मराठी is 5 code points; conjuncts (e.g. क्ष) are several code points. Don't claim "each letter = 3 bytes" for conjuncts or matras; say "प्रत्येक देवनागरी code point = 3 bytes".
- Digits in on-screen headlines: use Devanagari digits in Kalam font (AGENTS.md); keep Latin for units.
- Don't say Unicode covers "every language" (factcheck: 172 scripts in Unicode 17; some still unencoded).
- The 6.2 MB frame is raw, uncompressed; real video/photos are compressed (JPEG/H.264), so files are much smaller. Don't imply a 1-minute video = 9 GB.
- Raw CD rate is for uncompressed LPCM; MP3/AAC are smaller.
- Don't give exact voltage numbers or claim "noise never causes errors"; digital systems also use error correction (not sourced here, omit).
- Tukey/Shannon: say "श्रेय दिलं जातं" (credited), not "invented".
- INT4: only claim "smaller storage; may reduce accuracy". No IQ, brain-power or marks claims; no "AI thinks like brain".

## 9. Viral Curiosity and Retention Triggers
**Personal stakes (next 12 months):** Phone storage and data packs are counted in bytes: knowing 1 GB ≠ the same everywhere explains "128 GB phone shows less". A WhatsApp photo, a Marathi message, a Reel all become bytes you pay for in data/storage. And every AI app (ChatGPT, on-device models) is just bit-stored numbers: understanding this makes later AI lessons click. (Phone-shows-less claim is generally true because of OS space plus decimal/binary mix; do not give exact numbers without a source.)

**Thumbnail / OST triggers (≤ 4 words):**
1. "१ TB = ९३१ GB?"
2. "'क' = ३ बाइट्स!"
3. "फक्त ० आणि १"

**Mid-video re-hooks:**
- ~25% (end of beat 3): "फक्त ८ बटणांनी २५६ गोष्टी! पण 'क' साठी हे पुरेसं का? पुढे बघा."
- ~55% (middle of beat 5): "English 'A' ला १ byte, मराठी 'क' ला ३. असं का? आणि मराठी message महाग पडतं का?" (answer: more bytes, yes, as UTF-8; do not claim cost in rupees.)
- ~80% (start of beat 7): "तुमच्या एका फोटोत ६० लाख bytes... मग ChatGPT चं मॉडेल किती bits? शेवटी एक आश्चर्य."

**Long-form expansion (8–12 min deep dive):** "Hex, Unicode आणि emoji: संगणकाचं Marathi कसं लिहिलं गेलं" including UTF-8 bit patterns (110xxxxx / 1110xxxx), why mojibake (गडबड अक्षरं) happens, and building a mini Marathi text encoder in Python; or Lesson 2 "Logic gates: बिट्सवर गणित कसं".

## 10. Notes for the main session (memory)
No stored memory was available. The repo precedent: Devanagari digits in Kalam headlines; fact-checker PASS needed before render.
