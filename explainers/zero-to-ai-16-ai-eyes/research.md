# शून्य ते AI भाग १६: "AI ला डोळे: फोटो ओळखतं कसं?" — research

Checked: **2026-12-14** (December 2026). "opened" = page fetched and read; "search only" = seen only in search snippets, not opened.
Format target: ~2.5 min cartoon explainer, 14 beats, VERY simple Marathi, few numbers (max 4 on screen).

---
## 1. Core story (14 beats, simplest correct explanation)

Spine: **फोटो = अंकांचा तक्ता → AI छोट्या खुणा शोधतो (रेषा) → खुणा जोडून आकार → आकार जोडून वस्तू → हजारो उदाहरणांतून शिकतो → पण चुकूही शकतो.**
Rule of this episode: one idea per beat, one everyday example per beat, no jargon (no "convolution", "kernel", "backprop" in the voice-over; say "छोटी खिडकी/फिल्टर" at most once).

| # | Beat | Simplest content | Everyday analogy |
|---|------|------------------|------------------|
| 1 | Hook | तुझा फोन तुझा चेहरा ओळखतो, गॅलरीत "कुत्रा" शोधला की कुत्र्यांचे फोटो येतात. कसं? | Face unlock + gallery search |
| 2 | Where AI "sees" | गॅलरी सर्च, Google Lens, फेस अनलॉक, टोल/नंबरप्लेट कॅमेरा, शेतकऱ्याचं पिकाचं फोटो-ॲप | आपण रोज वापरतो |
| 3 | Callback: pixel (भाग १) | फोटो म्हणजे हजारो छोटे चौकोन (pixel); प्रत्येकाचा एक अंक (ब्राइटनेस). AI ला चित्र दिसत नाही, फक्त अंक | भाग १: सगळं bits/अंक |
| 4 | Computer ≠ human eye | आपल्याला "कुत्रा" दिसतो; AI ला फक्त अंकांचा तक्ता | रांगोळी जवळून पाहिली तर फक्त ठिपके |
| 5 | Step 1: edges | पहिला थर फक्त रेषा/कडा शोधतो: जिथे अंक झपाट्याने बदलतो तिथे कड | चित्र काढताना आधी बाह्यरेषा |
| 6 | Step 2: shapes | रेषा जोडून गोल, त्रिकोण, कोपरे; पुढच्या थरात कान, डोळा, नाक | लेगो: छोटे ठोकळे → भाग → पूर्ण वस्तू |
| 7 | Step 3: objects | आकार जोडून "कुत्रा" / "मांजर"; अंतिम थर म्हणतो "९०% कुत्रा" | डोळे+कान+शेपटी = कुत्रा |
| 8 | Callback: neural net (भाग ५) | हे थर म्हणजेच भाग ५ मधला neural network, फक्त फोटोसाठी | भाग ५ च्या थरांची रांग |
| 9 | How it learned | नियम कुणी लिहिले नाहीत; लाखो लेबल केलेले फोटो दाखवले; चुकला की सुधारला (ImageNet) | लहान मूल: "हा कुत्रा" हजार वेळा ऐकून शिकतं |
| 10 | 2012 moment | AlexNet: ImageNet स्पर्धेत चूक सुमारे १५%, दुसरा सुमारे २६%; मग सगळे याच मार्गाला | मोठी उडी, एका वर्षात |
| 11 | Today: AI that sees + talks | आता फोटो ChatGPT/Gemini ला दाखवून विचारता येतं ("हा रोग काय?"); फोटो + शब्द दोन्ही समजतात | फोटो काढून मित्राला विचारणं |
| 12 | India uses | FASTag/नंबरप्लेट कॅमेरा, पिकाचे रोग (Plantix), आधार फेस ऑथ; QR स्कॅन वेगळं (शिकणारं AI नाही, ठरलेला नियम) | UPI QR = नियमाने वाचणं, कुत्रा ओळखणं = शिकून |
| 13 | Limits | चुकतो: स्टिकरने फसतो, काही चेहऱ्यांवर जास्त चुका, चेहऱ्याची माहिती गोपनीयतेचा प्रश्न | आपणही अंधारात चुकतो; पण AI ची चूक आत्मविश्वासाने येते |
| 14 | Recap + CTA | ४ ओळी: अंक → रेषा → आकार → वस्तू; "AI ला डोळे नाहीत, गणित आहे"; पुढचा भाग | callback hook |

### Visual per beat (existing templates; one simple canvas visual each)
| # | Template | What is shown |
|---|----------|---------------|
| 1 | `hook_burst` | मोठा प्रश्न + फोन/चेहरा icon |
| 2 | `icon_grid` | ५ icons: गॅलरी, Lens, face unlock, टोल कॅमेरा, पीक-ॲप |
| 3 | `pixel_zoom` | फोटो → झूम → चौकोन → प्रत्येकात अंक (०–२५५) |
| 4 | `compare_split` | डावीकडे "आपल्याला: कुत्रा", उजवीकडे "AI ला: ४२ ९० १७…" |
| 5 | `neural_net` (थर १ highlighted) or `macro_zoom` | कडा/रेषा उजळतात |
| 6 | `flow_chain` | रेषा → आकार → कान/डोळा |
| 7 | `flow_chain` / `list_reveal` | आकार → "कुत्रा ९०%" |
| 8 | `neural_net` | थरांची रांग, "भाग ५" टॅग |
| 9 | `icon_grid` | फोटोंची जाळी + लेबल "कुत्रा/मांजर", "१००० प्रकार" |
| 10 | `bar_chart` or `counter_stat` | चूक: २६% (दुसरा) vs १५% (AlexNet), २०१२ |
| 11 | `flow_chain` | फोटो + प्रश्न → AI → उत्तर |
| 12 | `icon_grid` / `compare_split` | नंबरप्लेट कॅमेरा, पीक-ॲप; QR(नियम) vs कुत्रा(शिकलेलं) |
| 13 | `compare_split` | स्टॉप-साइन + स्टिकर → "वेग मर्यादा"; ३ मर्यादा |
| 14 | `cheat_sheet` or `list_reveal` + `outro_cta` | ४ ओळींचं recap |

Callbacks: भाग १ (pixel/bits/अंक) in beats 3–4; भाग ५ (neural network थर) in beat 8; भाग १३ (diffusion: चित्र निर्माण, उलट दिशा) optionally one line in 14 ("AI चित्र बनवतोही, ओळखतोही").

---
## 2. Facts table

| Claim | Exact number/date | Source URL | Confidence |
|---|---|---|---|
| ImageNet: large labelled image dataset, shown first at CVPR 2009, Fei-Fei Li's project (idea from 2006) | ~14.2 million images labelled (14,197,122 on 30 Apr 2010 stats); 21,841 categories | https://en.wikipedia.org/wiki/ImageNet (opened 2026-12-14) | high |
| ILSVRC contest: 1,000 classes, ~1.2 million training images | 1000 classes; 1.2M train images | https://en.wikipedia.org/wiki/ImageNet and https://en.wikipedia.org/wiki/AlexNet (both opened) | high |
| AlexNet (Krizhevsky, Sutskever, Hinton) won ILSVRC 2012; top-5 error | 15.3%; runner-up ≈26% ("more than 10.8 percentage points better"; commonly stated 26.2%); entered 30 Sep 2012; trained on two GTX 580 GPUs | https://en.wikipedia.org/wiki/AlexNet (opened; did NOT print 26.2 itself, only ">10.8 points") ; 26.2% in https://www.ccs.neu.edu/home/hand/teaching/cs7150-spring-2021/day10_annotated.pdf (search snippet only) | high for 15.3%; med for exact 26.2 (say "सुमारे २६%") |
| AlexNet paper itself (NeurIPS 2012) — network size | 60 million parameters, 500,000 neurons; abstract quoted top-1/top-5 39.7%/18.9% for the 2012 variant (paper also reports 37.5%/17.0% on ILSVRC-2010). So numbers vary by which entry. | https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf (opened) | med (versions differ; use only "सुमारे १५%" from the contest result, or avoid precise numbers) |
| Vision Transformer: image cut into 16×16 patches treated like words; matches top CNNs when pre-trained on lots of data | submitted 22 Oct 2020 (v2 3 Jun 2021) | https://arxiv.org/abs/2010.11929 (opened) | high |
| What CNN layers learn (early layers = edges/textures, later = parts/objects) | visualisation paper, Zeiler & Fergus | https://arxiv.org/abs/1311.2901 (opened: abstract confirms visualising intermediate layers; "edges→parts→objects" is the standard reading, abstract does not say it in those words) | med-high |
| Gemini is "natively multimodal" (text, images, audio, video from the start) — Google's claim | announced 6 Dec 2023 | https://blog.google/technology/ai/google-gemini-ai/ (opened) | high (vendor claim; attribute "गुगलच्या मते") |
| Google Lens usage | "nearly 20 billion visual searches every month" (Oct 2024); "This year, Lens surpassed 50 billion queries per month" (Google Search blog, 9 Dec 2026). Another outlet says the 50B may be all visual search, not Lens only | https://blog.google/products/search/google-search-lens-october-2024-updates (opened); https://blog.google/products-and-platforms/products/search/search-ai-transformation-2026/ (opened); PPC Land via search only | med (vendor claim; two Google posts agree on growth; use "अब्जावधी" if unsure) |
| Face ID (Apple) | random person <1 in 1,000,000 chance; higher for twins, siblings, children under 13 | https://support.apple.com/en-us/102381 (opened) | high (vendor claim) |
| Aadhaar face authentication volume | Nov 2025: 28.29 crore face-auth transactions (vs 12.04 crore Nov 2024); 200 crore cumulative on 10 Aug 2025; single-day >1.5 crore on 1 Sep 2025 | https://pib.gov.in/PressReleasePage.aspx?PRID=2154278 and https://pib.gov.in/PressReleasePage.aspx?PRID=2141878 (both 403 on fetch; figures from search snippets only); https://uidai.gov.in/images/UIDAI_records_231_crore_Aadhaar_authentication_transactions_in_November_2025.pdf (search only) | med (PIB/UIDAI primary but not opened; re-verify before using any number) |
| India's barrier-free tolling: ANPR cameras + FASTag, no stopping | first at Choryasi (Surat) NH-48 launched ~1–2 May 2026; ~41,500 vehicles first day; no valid FASTag → e-notice, 72 hours to pay normal fee, then double | https://www.pib.gov.in/PressReleasePage.aspx?PRID=2257491 (403 on fetch; snippet only); https://www.pib.gov.in/PressReleasePage.aspx?PRID=2275237 (search only) | med |
| MLFF scope | awarded at 17 plazas, 5 live (Choryasi, Mundka, Gharaunda, Manoharpura, Daulatpura) at date of that PIB release; national coverage targets disagree (Dec 2026 vs Mar 2027) | https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287760 (search only) | med; do NOT claim a nationwide date |
| Plantix (crop-disease photo app, India-origin) | >500 plant threats, 50 major crops; ~10M accessed Feb 2022–Feb 2023, ~80% India; no accuracy figure published on that page. User counts vary by source (1M monthly active vs 7M India downloads vs 10M) | https://agritechobservatory.review.fao.org/en/plantix-crop-doctor (opened) ; https://bigdata.cgiar.org/digital-intervention/plant-disease-diagnosis-using-artificial-intelligence-a-case-study-on-plantix/ (search only) | med; say "लाखो शेतकरी" at most |
| QR code is a fixed pattern, not a learning AI: invented 1994 by Masahiro Hara (Denso Wave); three corner squares locate it; Reed-Solomon error correction; ISO/IEC 18004 | 1994; ISO/IEC 18004:2024 | https://en.wikipedia.org/wiki/QR_code (opened) | high |
| Stickers on a stop sign fool a classifier (Eykholt et al.) | 100% targeted misclassification in lab images; ~85% in moving-vehicle field test (fetch summary; verify in paper before quoting %) | https://arxiv.org/abs/1707.08945 (opened) | med-high (research result, not a real-road incident) |
| Bias: commercial gender classifiers worse on darker-skinned women (Gender Shades, MIT, 2018) | error up to 34.7% for darker-skinned females vs max 0.8% for lighter-skinned males | https://proceedings.mlr.press/v81/buolamwini18a.html (opened); https://www.media.mit.edu/projects/gender-shades/overview/ (opened, says "over one in three" worst case) | high (2018 systems; vendors later improved — say so) |
| Delhi Police FRT uses 80% match as "positive" (via RTI, Internet Freedom Foundation); critics: no stated reason | 80% threshold; reported Aug 2022 | https://www.biometricupdate.com/202208/indian-police-using-80-percent-facial-recognition-confidence-threshold (search only); https://oecd.ai/en/incidents/2022-08-16-965b (search only) | med (RTI-based reporting; secondary) |
| India privacy law: DPDP Act 2023; DPDP Rules notified 13/14 Nov 2025 (sources differ by one day); phased in, full compliance ~18 months | Rules Nov 2025; consent is central. Search did NOT confirm any special rule for face/biometric data | https://pib.gov.in/PressReleasePage.aspx?PRID=2190655 (search only) | med; do NOT claim "faces are specially protected" |
| NITI Aayog Responsible AI paper on facial recognition: draft Nov 2022, final Apr 2024 | recommends safeguards/data-protection norms | https://www.niti.gov.in/sites/default/files/2024-06/Responsible%20AI%20for%20All%20-%20Adopting%20the%20Framework%20A%20use-case%20approach%20on%20Facial%20Recognition%20Technology_0.pdf (search only) | med |

**Not found / dropped (do not use):** Google Photos "dog" search stats, Apple "30,000 dots" (not on the Apple page), Touch ID 1-in-50,000 (not on page), any crop-app accuracy %, any claim about NPCI running ANPR.

Surprising numbers needing 2 sources: 15.3% (Wikipedia + NeurIPS paper variant; both agree on contest win); Lens 20B→50B (two Google posts only; one outlet questions scope) — hence use "अब्जावधी" not the digit.

---
## 3. Hook angles (Marathi, ≤10 words)
1. (Question) **फोन तुझा चेहरा कसा ओळखतो? त्याला डोळेच नाहीत!** — 8 words
2. (Contradiction) **AI ला फोटो दिसतच नाही, फक्त अंक!** — 7 words
3. (Surprising number) **२०१२ मध्ये AI ची चूक अचानक निम्मी झाली.** — 8 words (basis: ~26% → ~15%, "जवळपास निम्मी" is loose: 15.3/26.2 = 58%; safer variant: **१५ टक्के चूक: AI च्या डोळ्यांचा क्षण.**) Prefer hooks 1 or 2.

---
## 4. Simplest home analogies (pick ≤4 for script)
- **Pixel = रांगोळीचे ठिपके**; जवळून पाहिलं की ठिपकेच, लांबून चित्र. AI ला फक्त ठिपक्यांचे अंक.
- **Layers = लेगो**: छोटे ठोकळे → चाक/दार → पूर्ण गाडी. (रेषा → कान/डोळा → कुत्रा)
- **Learning = लहान मूल**: "हा कुत्रा, हा कुत्रा" हजार वेळा; नियम कोणी सांगत नाही, नमुने दाखवले.
- **QR vs कुत्रा**: QR = ठरलेली खूण, नियमाने वाचणे (कोपऱ्यात ३ चौकोन); कुत्रा ओळखणे = शिकून. (UPI QR स्कॅन "AI" नाही.)
- **Sticker fooling**: आपण "STOP" वरचं स्टिकर पाहूनही STOP म्हणतो; AI ला काही पिक्सेलचा बदल खूप वाटू शकतो.
- Numbers to keep: max ४ on screen: **१५% (२०१२)**, **१००० प्रकार** (ImageNet contest), **१०,००,००० मध्ये १ (Face ID, ॲपलच्या मते)**, optionally **१४ दशलक्ष फोटो**.

## 5. Visual ideas per beat
See §1 table. Extra notes:
- Beat 3/4: `pixel_zoom` on a dog emoji/cartoon; show grid of numbers 0–255 (भाग १ callback: "अंकच").
- Beat 5–7: three-step strip; keep text ≤ 3 words per box; cartoon dog assembled from lines → circles → ears.
- Beat 9: grid of small dog/cat tiles with ✓ labels; counter "१००० प्रकार".
- Beat 10: two bars (२६% vs १५%) with "२०१२" tag; don't show decimals.
- Beat 12: split screen "QR: नियम" vs "कुत्रा: शिकलेलं"; icons for toll camera and crop leaf.
- Beat 13: three small cards: "स्टिकरने फसवणे", "सगळ्यांसाठी सारखं नाही", "चेहरा = खाजगी माहिती".

## 6. Pitfalls
- **UPI QR scanning is NOT AI recognition**: it is a deterministic decoder (finder squares + error correction). Say it is "नियमाने", not "AI ने". Don't say Google Pay "AI ने QR ओळखतो".
- **AI doesn't "see" or "understand"**; avoid "AI ला डोळे आहेत" literally. Frame: "कॅमेरा = डोळा, गणित = मेंदू".
- **Don't say CNN "learns edges first" as hard law**: it's the typical pattern seen in visualisations, not a rule written by humans. Use "साधारणपणे".
- **AlexNet**: say "२०१२ मधील स्पर्धा; चूक सुमारे १५%; दुसरा सुमारे २६%". Figures differ by entry/version (15.3% contest; paper abstract variants 17.0/18.9% top-5). Don't say "AlexNet invented deep learning" (CNNs existed from 1980s–90s; GPUs + ImageNet made it work).
- **Lens 50 billion**: may be all visual search; attribute to Google, or say "अब्जावधी".
- **Face ID 1-in-a-million is Apple's own claim**; mention twins/children caveat if used. Don't generalise to all phones (Android face unlock varies; not researched).
- **Aadhaar face auth**: UIDAI/PIB pages were not opened (403). Re-verify before quoting; don't claim its accuracy or liveness mechanism. Don't say it is "mandatory".
- **FASTag vs ANPR**: FASTag = RFID tag (not vision AI); the camera/ANPR part is the vision. MLFF is rolling out, a few plazas as of mid-2026; do NOT say "आता सर्व टोल बॅरियर-फ्री". Do NOT claim NPCI runs ANPR.
- **Crop apps**: no published accuracy found; say "फोटोवरून रोग सुचवतो", "अंतिम निर्णय कृषी तज्ञाचा". No claim of "९९% बरोबर".
- **Bias**: Gender Shades is 2018 and tested gender classification, not identification; vendors improved afterwards. Say "२०१८ च्या अभ्यासात". Don't say all face recognition is racist or all police use is wrong.
- **Stickers**: research experiment (lab/test setup), not real road accidents. Don't say "सेल्फ-ड्रायव्हिंग कार अशा फसल्या".
- **Delhi Police 80%**: RTI-reported via advocacy group; if used, label "RTI नुसार". Skip the Sep 2026 Supreme Court affidavit claim (unverified).
- **Privacy law**: DPDP Act 2023/Rules 2025 exist, but no confirmed special face/biometric rule found; keep to "चेहरा ही खाजगी माहिती; परवानगी महत्त्वाची".
- Keep Marathi simple: avoid "convolution", "feature map", "transformer", "multimodal" in voice-over (use "फोटो आणि शब्द दोन्ही समजणारा AI").

---
## 7. Viral Curiosity & Retention Triggers (3-Trigger Test)

**Personal stakes (next 12 months):** फोनचा face unlock, गॅलरी सर्च, Lens वरून वस्तू/झाड/गणिताचा प्रश्न शोधणे, टोलवर नंबरप्लेट कॅमेऱ्याने आपोआप पैसे कपात आणि ई-नोटीस (72 तासांत पैसे न भरल्यास दुप्पट शुल्क, PIB). तुझा चेहरा कुठे वापरला जातो, याची परवानगी तुझ्या हातात ठेवा.

**3 Thumbnail / OST triggers (≤4 words):**
1. "AI ला डोळे नाहीत!"
2. "फोटो = फक्त अंक"
3. "स्टिकरने AI फसतो"

**3 Mid-video re-hooks:**
- ~25% (beat 4): "AI ला कुत्रा दिसत नाही — मग त्याला समजतं कसं?" (मग रेषांपासून सुरुवात.)
- ~55% (beat 9–10): "नियम कुणी लिहिलेच नाहीत... तरी २०१२ मध्ये एकाच दिवसात सगळं बदललं."
- ~80% (beat 13): "इतका हुशार AI एका स्टिकरने फसतो! कसं?"

**Long-form expansion (8–12 min):** "AI डोळे कसे शिकतो" deep-dive: pixel → filter मॅजिक (हाताने एक छोटं filter चालवून कडा दाखवणे) → CNN थर visualisation (Zeiler-Fergus) → ImageNet कथा (Fei-Fei Li, labeling) → AlexNet 2012 → Vision Transformer (फोटो = १६×१६ तुकडे) → Gemini/ChatGPT फोटो इनपुट → भारतीय वापर (टोल, पीक, आधार) → bias आणि adversarial stickers → privacy/DPDP. Possible follow-up Shorts: "QR vs AI", "टोलवर कॅमेरा कसा नंबर वाचतो".
