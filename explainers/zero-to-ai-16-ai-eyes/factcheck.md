# Fact-check: zero-to-ai-16-ai-eyes (शून्य ते AI भाग १६: AI Vision)

Checked: 2026-12-14. Sources: the brief's `sources`, plus independent checks (CACM reprint of the AlexNet paper, the ILSVRC survey arXiv 1409.0575, the arXiv HTML of Eykholt et al., the MIT Media Lab Gender Shades page, the FAO Plantix page, and both Google Lens blog posts).

Legend: ✅ correct · ⚠️ imprecise · ❌ wrong · ❓ unverifiable

## Claims

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|-------|-------|---------|----------|-----------------------|
| 1 | Hook | "डोळे नाहीत… तरी फोन चेहरा ओळखतो!" (the phone has no eyes, yet it recognises faces) | ✅ | Rhetorical. The phone has a camera but no biological "seeing". The video resolves this itself ("फक्त अंक आणि गणित"). Face ID uses neural networks: https://support.apple.com/en-us/102381 | None |
| 2 | Everyday | Face unlock, gallery search for "कुत्रा", a crop app: everyday AI vision | ✅ | Plantix does photo diagnosis with AI: https://agritechobservatory.review.fao.org/en/plantix-crop-doctor. Searching photos by object is a standard feature in Google Photos and Apple Photos. | Optional: "कुत्र्यांचेच" slightly over-promises because results can miss some photos. Acceptable as everyday speech. |
| 3 | Everyday | "Google च्या मते, Lens वर दर महिन्याला अब्जावधी शोध" (according to Google, billions of Lens searches every month) | ✅ | "nearly 20 billion visual searches every month" (Oct 2024): https://blog.google/products/search/google-search-lens-october-2024-updates ; "Lens surpassed 50 billion queries per month" (2026): https://blog.google/products-and-platforms/products/search/search-ai-transformation-2026/ . The claim is attributed to Google and, if anything, understates the number. | None |
| 4 | Rangoli | A photo is lakhs of small dots called pixels | ✅ | A 1080p frame has about 20 lakh pixels and a 12 MP photo about 1.2 crore, so "लाखो" (lakhs) is a safe lower bound. https://en.wikipedia.org/wiki/Pixel | None |
| 5 | OnlyNumbers | AI only gets numbers, and each dot is colour numbers (RGB 255,200,61 shown) | ✅ | Standard 8-bit RGB representation, with values from 0 to 255. https://en.wikipedia.org/wiki/RGB_color_model | None |
| 6 | OnlyNumbers / DogLayers | Callbacks: "भाग 1" = everything is numbers; "भाग 5" = neural network layers | ❓ | Internal to the series. research.md maps भाग १ to bits/numbers and भाग ५ to neural networks. I could not confirm this from published episodes. | Owner to confirm the episode numbers |
| 7 | Edges | AI's first step roughly finds outlines: an edge is where the number changes suddenly | ✅ | Zeiler & Fergus visualisations show that first-layer filters respond to edges and colour blobs: https://arxiv.org/abs/1311.2901 . The script already hedges with "साधारण" (roughly). The definition of an edge as a sharp intensity change is correct. | None |
| 8 | LegoShapes / DogLayers | Lines combine into curves and corners, then ears, eyes and nose, then "बहुधा कुत्रा" (probably a dog) | ✅ | The hierarchy of features (edges, then parts, then objects) is the standard reading of https://arxiv.org/abs/1311.2901 . "बहुधा" (probably) is a good probabilistic hedge. | None |
| 9 | ChildLearns | Nobody wrote the rules; it learns from repeated labelled examples | ✅ | Supervised training on labelled data: https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf | None |
| 10 | LabelledPhotos | ImageNet has lakhs of photos, each with a name, and the model improves after each mistake | ✅ | About 14 million labelled images (1.4 crore); the ILSVRC subset has about 1.2 million training images (12 lakh). https://en.wikipedia.org/wiki/ImageNet , https://arxiv.org/abs/1409.0575 | None ("लाखो" is a safe understatement) |
| 11 | AlexNet2012 | 2012: a big image-recognition competition, won by AlexNet | ✅ | ILSVRC-2012, won by SuperVision (AlexNet): https://cacm.acm.org/research/imagenet-classification-with-deep-convolutional-neural-networks | None |
| 12 | AlexNet2012 (VO + bar_chart) | Runner-up top-5 error "सुमारे 26%" (about 26%); AlexNet "फक्त 15%" (only 15%) | ✅ | The paper reports 15.3% against 26.2% for the second-best entry. The ILSVRC survey (arXiv 1409.0575) lists ISI at 26.2%. Note that the survey gives 16.4% for SuperVision's entry trained without extra data; 15.3% is the entry that used extra Fall-2011 data and is the figure everyone quotes. Rounding to 15 and 26 is fine. | Optional: "AlexNet ची — फक्त सुमारे 15 टक्के!" for symmetry |
| 13 | AlexNet2012 | "तिथून सगळे याच वाटेने" (everyone followed this path from then on) | ✅ | ILSVRC 2013 and later winners were all CNN-based (arXiv 1409.0575). It is a loose but fair summary. | None |
| 14 | AskPhoto | You can show ChatGPT or Gemini a photo and ask about it; a crop app suggests the disease from a leaf photo; the final advice should come from an expert | ✅ | Gemini is multimodal (Google's claim): https://blog.google/technology/ai/google-gemini-ai/ ; for Plantix see the FAO link above. No accuracy claim is made, and the advice to see an expert is appropriate. | None |
| 15 | QRisNotAI | UPI QR scanning is not AI; it reads by fixed rules | ✅ | QR decoding is deterministic: finder patterns, then Reed-Solomon error correction (ISO/IEC 18004). https://en.wikipedia.org/wiki/QR_code . Nuance: some scanner libraries use ML only to locate the code in the camera frame; the reading itself is rule-based. | None |
| 16 | QRisNotAI | "आणि हा हुशार AI… **एका स्टिकरने** फसतो!" (this clever AI is fooled by **one sticker**) | ⚠️ | The cited experiment (Eykholt et al.) used "a set of black and white stickers", not a single sticker. It also targeted road-sign classifiers (LISA-CNN, GTSRB-CNN), not the dog/face AI that "हा" (this) points to. https://arxiv.org/abs/1707.08945 (the HTML version says "a set of black and white stickers") | voiceover: `पण थांबा! UPI चा QR स्कॅन AI नाही. तो ठरलेल्या नियमाने वाचतो. कुत्रा ओळखणं मात्र शिकून! आणि असा हुशार AI… काही स्टिकरनी फसतो!` · spoken_voiceover: `पण थांबा! यूपीआयचा क्यूआर स्कॅन एआय नाही. तो ठरलेल्या नियमाने वाचतो. कुत्रा ओळखणं मात्र शिकून! आणि असा हुशार एआय… काही स्टिकरनी फसतो!` |
| 17 | Limits | Researchers stuck stickers on a STOP sign and in the experiment the AI saw a different sign | ✅ | 100% targeted misclassification in lab images and 84.8% of frames from a moving vehicle. The stop sign was read as "Speed Limit 45" (LISA-CNN). https://arxiv.org/abs/1707.08945 . The script correctly says "प्रयोगात" (in an experiment). | None |
| 18 | Limits | "एका अभ्यासात, काही चेहऱ्यांवर जास्त चुका" (in one study, more errors on some faces), with the point "(अभ्यास)" | ⚠️ | Gender Shades (2018) tested *gender classification* by commercial systems (IBM, Microsoft, Face++), with errors up to 34.7% for darker-skinned women against at most 0.8% for lighter-skinned men. https://proceedings.mlr.press/v81/buolamwini18a.html , https://www.media.mit.edu/projects/gender-shades/overview/ . Placed right after face unlock, the line suggests today's phone face recognition. The study is 2018 and vendors improved afterwards, and research.md itself asks to say "२०१८". | voiceover: `संशोधकांनी STOP बोर्डवर स्टिकर लावले. प्रयोगात AI ला वेगळाच बोर्ड वाटला! २०१८ च्या एका अभ्यासात, काही चेहऱ्यांवर जास्त चुका. आणि तुमचा चेहरा खाजगी आहे — परवानगी जपून द्या!` · spoken_voiceover: `संशोधकांनी स्टॉप बोर्डवर स्टिकर लावले. प्रयोगात एआयला वेगळाच बोर्ड वाटला! दोन हजार अठराच्या एका अभ्यासात, काही चेहऱ्यांवर जास्त चुका. आणि तुमचा चेहरा खाजगी आहे — परवानगी जपून द्या!` · params.points[1]: `काही चेहऱ्यांवर जास्त चुका (२०१८ अभ्यास)` |
| 19 | Limits | A face is private information; give permission carefully | ✅ | This is advice, not a factual claim. It is consistent with the consent-based DPDP Act 2023. No special biometric rule is claimed, which is correct. | None |
| 20 | Recap | Numbers, then lines, then shapes, then object; "डोळे नाहीत — फक्त अंक आणि गणित" (no eyes, only numbers and maths) | ✅ | Summary of claims 5 to 8. | None |
| 21 | Outro | Next episode: "AI खोटं का बोलतं?" (why does AI lie?) | ❓ | A series plan, not a factual claim. | None |
| 22 | Description | "टॉप-५ चूक सुमारे १५% vs सुमारे २६%" (top-5 error about 15% vs about 26%), "Gender Shades अभ्यास (२०१८)", "Lens: दर महिन्याला अब्जावधी शोध" (billions of Lens searches a month), "माहिती डिसेंबर २०२६ पर्यंतची" (information as of December 2026) | ✅ | Same evidence as claims 3, 12 and 18. | None |

## Number and translation consistency (`voiceover` vs `spoken_voiceover`)

| Item | voiceover | spoken_voiceover | OK |
|------|-----------|------------------|----|
| Year | 2012 | दोन हजार बारा | ✅ |
| Runner-up | 26 टक्के | सव्वीस टक्के | ✅ |
| AlexNet | 15 टक्के | पंधरा टक्के | ✅ |
| Callbacks | भाग 1 / भाग 5 / भाग 16 | भाग एक / भाग पाच / भाग सोळा | ✅ |
| Bar chart | 26 / 15 with unit %, "टॉप-५" | matches the VO | ✅ |
| OST digits | २०१२, १, २, ३, १६ in Devanagari | n/a | ✅ |

Technical terms: "कड" (edge), "पिक्सेल", "न्यूरल नेटवर्कचे थर" (neural-network layers), "टॉप-५ चूक" (top-5 error) and "बहुधा कुत्रा" (probably a dog) are all correct and simple. No mismatches.

## Wikipedia-only check
ImageNet, AlexNet and QR claims are each backed by a non-Wikipedia source: the NeurIPS/CACM paper, the ILSVRC survey (arXiv 1409.0575) and ISO/IEC 18004.

## Summary
- ❌: 0
- ⚠️: 2 (#16 "एका स्टिकरने" (one sticker), #18 Gender Shades needs "२०१८")
- ❓: 2 (series-internal; not blocking)

Applying both fixes is recommended. Each is a one-phrase change and keeps the VO within the length limits.

**Verdict: PASS** (0 ❌, 2 ⚠️)
