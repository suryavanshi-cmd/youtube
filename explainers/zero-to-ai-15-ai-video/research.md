# शून्य ते AI भाग १५: "AI पूर्ण व्हिडिओ कसा बनवतं?" — research

Date checked: **2026-12-14** (December 2026). Status key: **opened** = page fetched and read this session; **search only** = seen only in search-result snippets (do NOT state as fact in the script without a re-check). "(derived)" = our own arithmetic.

Series callbacks: भाग १३ (diffusion: noise -> picture, removing noise step by step), भाग ६ (tokens/attention), भाग १४ (AI voice).

---

## 1. Core story (14 beats, ~2.5 min) — one simple canvas visual per beat

Simplest correct explanation: **A video is just many pictures shown very fast (flip-book). AI video = the भाग १३ trick (noise -> clean picture) done for a whole stack of pictures together, so neighbouring pictures stay matching. It learned from huge numbers of videos what usually follows what. It is pattern-guessing, not understanding physics, so it makes slips. Newer models (Veo 3 onward) make sound together with picture. Because it looks so real, watermarks/labels exist, but they are not a lie detector.**

Wording rule for the script: say "frames" as "चित्रं / फ्रेम", "latent/spacetime patch" only as "छोटे छोटे वेळ-जागेचे तुकडे" (and only if at all; optional).

| # | Beat | Simple analogy / line | Canvas visual (one per beat) |
|---|---|---|---|
| 1 | Hook | "हा व्हिडिओ कोणी शूट केलेला नाही" — a reel that looks real but no camera | Phone-frame reel with a "कॅमेरा: ० " counter |
| 2 | Where you meet it | Instagram reels, WhatsApp forward of "कोणाचा तरी" shocking clip | 3 phone cards: Reel / WhatsApp forward / YouTube Short |
| 3 | What is a video? | Flip-book / cartoon: many still drawings flipped fast = movement | Stack of cards flipping; counter "२४ चित्रं = १ सेकंद" |
| 4 | Callback भाग १३ | Image AI: noise -> picture, step by step | Grain square clearing into a picture (reuse denoise_steps idea) |
| 5 | Naive idea fails | If each frame is made separately, the dog changes colour every frame (flicker) | 4 frames in a row, the object's colour/shape jumps |
| 6 | Fix: all frames together | Treat the whole flip-book as ONE block of noise; clean them together so frames agree with neighbours | Row of noisy frames, all clearing simultaneously with arrows between neighbours |
| 7 | Text steers it | Words (prompt) say what to draw, same as in images | Text "समुद्रकिनारी धावणारा कुत्रा" -> arrow -> frame row |
| 8 | How it learned | Saw a huge number of videos + captions; learned "what usually comes next" | Many mini video thumbnails flowing into a box -> "पॅटर्न" |
| 9 | Pattern, not physics | Doesn't know why glass breaks, only how it usually looks; so slips | Glass shatters wrongly / object vanishes between frames |
| 10 | Short clips | Clips are short (Veo 8 s; Kling 3.0 up to 15 s); longer = stitching | Timeline bar 8 s / 15 s with "जोडलेले तुकडे" |
| 11 | Sound too | Veo 3 onward: dialogue + sound effects generated with picture (earlier, video was silent) | Waveform appearing under frame row |
| 12 | Who makes it | Google Veo / Flow, Kling, Runway, Meta Vibes; OpenAI Sora was shut down 2026 | 4 name tags + one crossed-out "Sora (बंद)" |
| 13 | Real or fake? | Invisible watermark (SynthID), metadata labels (C2PA), India's rule to label; none is a lie detector | Shield icon with 3 layers; "लेबल नाही = खरं नाही असं नाही" |
| 14 | Recap + CTA | Flip-book + noise cleaned together + pattern guess + check before you forward | 3 icons list; last: "फॉरवर्ड करण्याआधी थांबा" |

(Beat 4 links back to "भाग १३"; beat 14 callback: noise -> picture, now noise -> movie.)

---

## 2. Facts table

| Claim | Exact number / date | Source URL | Status | Confidence |
|---|---|---|---|---|
| Video diffusion is "a natural extension of the standard image diffusion architecture"; trained jointly on image + video | Ho et al., arXiv 7 Apr 2022 (v2 22 Jun 2022) | https://arxiv.org/abs/2204.03458 | opened (abstract only; 3D U-Net details NOT read) | high |
| Sora (OpenAI) = text-conditional diffusion on videos+images of variable duration/resolution; transformer on "spacetime patches" of compressed latent video | Post dated 15 Feb 2024 | https://openai.com/index/video-generation-models-as-world-simulators/ | opened | high |
| Same post: "Model and implementation details are not included"; training data not disclosed | 15 Feb 2024 | https://openai.com/index/video-generation-models-as-world-simulators/ | opened | high |
| Same post: Sora can make "a minute of high fidelity video"; "does not accurately model the physics of many basic interactions, like glass shattering" | 15 Feb 2024 | same | opened | high |
| Sora 2 launched with "synchronized dialogue and sound effects"; admits "far from perfect and makes plenty of mistakes" | Page dated 30 Sep 2025 | https://openai.com/index/sora-2/ | opened | high |
| OpenAI announced it will "discontinue Sora in the consumer app and API"; reason tied to compute demand (WSJ first reported) | Announced 24 Mar 2026 | https://www.cbsnews.com/news/sora-ai-openai-discontinues/ | opened | high |
| OpenAI's Sora 2 page says "As of April 26, 2026, the Sora product is no longer available" | 26 Apr 2026 | https://openai.com/index/sora-2/ | opened (note added to page) | high. API shutdown date 24 Sep 2026 = secondary reports only (search only, TechCrunch https://techcrunch.com/2026/03/24/openais-sora-was-the-creepiest-app-on-your-phone-now-its-shutting-down/) |
| Google DeepMind Veo page: latest "Veo 3.1", "generating all audio natively" (sound effects, ambient, dialogue); "Veo videos are 8 seconds long"; 1080p and 4K; "videos made with Veo will be marked with SynthID" | Page read 2026-12-14 | https://deepmind.google/models/veo/ | opened | high (vendor claims) |
| Veo 3 in India via Google AI Pro; 8-second videos "inclusive of sound"; photo-based videos show visible watermark; all carry invisible SynthID | 3 Jul 2025 | https://blog.google/intl/en-in/company-news/technology/veo-3-launches-in-india/ | opened | high |
| Veo 3.1 + Flow update: richer audio, stronger prompt adherence; Flow has generated "over 275 million videos" (incl. Veo 2 and Veo 3) | 15 Oct 2025 | https://blog.google/innovation-and-ai/products/veo-updates-flow/ | opened | high (vendor number; as of Oct 2025, now stale) |
| Whether Veo 3.1 specifically is live in India / any free tier | unknown | — | search only, NOT confirmed | low: do not claim "free" |
| Kling Video 3.0: up to 15 s clips, native multi-language audio, "improved element consistency"; Kling "serves over 60 million creators", 600M+ videos (vendor claims) | 6 Feb 2026 | https://mrem.bernama.com/viewsm.php?idm=53441 (press release reprint); original https://www.globenewswire.com/news-release/2026/02/05/3232837/0/en/Kling-AI-Launches-3-0-Model-Ushering-in-an-Era-Where-Everyone-Can-Be-a-Director.html (403, not opened) | opened (Bernama copy) | med-high |
| Kling 4.0 reportedly launched, ~30 s clips; dates conflict (29 Sep vs 15 Oct 2026) | Sep/Oct 2026 | https://www.thestar.com.my/tech/tech-news/2026/09/29/kuaishous-ai-video-spinoff-unveils-new-model-in-bytedance-chase | search only; dates conflict | low: do not use |
| Runway Gen-4.5: vendor says #1 on Artificial Analysis text-to-video, 1,247 Elo (Veo 3 1,226; Kling 2.5 1,225; Sora 2 Pro 1,206), as of 30 Nov 2025; no architecture/training data disclosed; admits effects before causes, objects vanish/appear, "success bias" | 1 Dec 2025 | https://runway.com/research/introducing-runway-gen-4.5 | opened | high (vendor claim; skip Elo in script, it is a ranking not a fact) |
| Meta Vibes: feed of AI-generated short videos inside the Meta AI app and meta.ai; remix, cross-post to Instagram/Facebook | 25 Sep 2025 | https://about.fb.com/news/2025/09/introducing-vibes-ai-videos/ | opened. Page names no models. "Midjourney / Black Forest Labs partnership" = search only (TechCrunch https://techcrunch.com/2025/09/25/meta-launches-vibes-a-short-form-video-feed-of-ai-slop/) | high for Vibes; Midjourney claim low |
| SynthID in video = invisible watermark in the pixels of every frame; Gemini can check videos (under 90 s, <=100 MB, ~10 checks per 24 h); "Gemini can currently only recognize content created by Google AI tools"; no watermark does not prove authentic | Help page read 2026-12-14 | https://support.google.com/gemini/answer/16722517?hl=en | opened | high |
| SynthID Detector now also checks C2PA Content Credentials; OpenAI, NVIDIA, Kakao, Apple, HeyGen named as partners; no numbers given | 10 Dec 2026 | https://blog.google/innovation-and-ai/technology/ai/new-updates-to-synthid-detector | opened | high (very fresh; vendor announcement; "partners" meaning not detailed) |
| Google: C2PA Content Credentials for video on Pixel 8/9/10 "in the coming weeks"; verification in Gemini app from that day; Search/Chrome "in the coming months" | 19 May 2026 | https://blog.google/innovation-and-ai/products/making-it-easier-to-understand-how-content-was-created-and-edited/ | opened | high (announcement; rollout state unverified) |
| India: IT (Intermediary Guidelines) Amendment Rules 2026 define "synthetically generated information" (SGI), require prominent labels, embed metadata where feasible; takedown after actual knowledge 36 h -> 3 h; notified 10 Feb 2026, effective 20 Feb 2026; large social platforms (50 lakh+ users) must get users to declare SGI and label it | 10/20 Feb 2026 | https://www.nishithdesai.com/research-and-articles/hotline/technology-law-analysis/deepfakes-disclosure-and-due-diligence-unpacking-indias-sgi-amendments-15532 | opened (law-firm analysis; Gazette text not opened) | med-high. Second source (search only): https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10 |
| A film/phone video typically shows ~24-30 frames per second | general knowledge, not vendor-stated | (any film-basics source; not fetched) | not sourced this session | high as general fact; frame it as "साधारण २४–३० चित्रं", never as a Veo spec |
| 8 s x 24 fps = 192 frames (derived) | derived | — | derived | med: only use as "सुमारे दोनशे चित्रं" with "साधारण" |

Numbers worth keeping in the script (only a few): **२४ चित्रं = १ सेकंद (साधारण)**, **८ सेकंद** (Veo clip), **१५ सेकंद** (Kling 3.0), **३ तास** (India takedown time, optional), **सुमारे १९२ चित्रं** (derived, optional).

---

## 3. Hook angles (Marathi, <=10 words)
1. "हा व्हिडिओ कोणीच शूट केलेला नाही!" (surprise/contradiction)
2. "८ सेकंदांचा व्हिडिओ, कॅमेरा शून्य. कसं?" (number)
3. "WhatsApp वरचा हा व्हिडिओ खरा आहे का?" (direct question, personal stakes)

---

## 4. Visual ideas per beat
See the table in section 1 (one canvas visual per beat). Extra cheap options: counter ticking 1..24 for one second of flip-book; "डावीकडे Noise उजवीकडे चित्र" slider reused from भाग १३; a before/after of "flicker" vs "stable" row; a lock/shield for SynthID; a ticking "३ तास" clock for the takedown rule.

---

## 5. Pitfalls
- **Methods not disclosed.** OpenAI's report says model and implementation details are not included; Runway gives no architecture/data; Veo, Kling: no full public recipe found. Safe to say: "Sora ने सांगितलं की ते diffusion + transformer वापरतं". Do NOT say "Veo/Kling exactly असंच करतात". Phrase generally: "बहुतेक आधुनिक मॉडेल्स diffusion कल्पनेवर आधारित" is an inference from OpenAI + 2022 paper, label it "सोप्या भाषेत".
- **Sora is gone.** Do not present Sora as available/latest. Older reels naming Sora exist; mention "OpenAI ने २०२६ मध्ये Sora बंद केलं" only with date (24 Mar 2026 announcement; 26 Apr 2026 product unavailable). Keep "world simulator" talk out (contested; LeCun-style criticism that realistic video != understanding physics; search only).
- "AI understands physics" is wrong/contested: vendors themselves list failures (glass, causality, object permanence). Say "पॅटर्न शिकतं", not "भौतिकशास्त्र समजतं".
- Do not claim "diffusion is the only way" or give frame counts as vendor specs.
- "Spacetime patches" is a Sora-report term; a beginner doesn't need it. If used, one line: "व्हिडिओचे छोटे वेळ-जागेचे तुकडे".
- Rankings/Elo and "best model" are vendor/leaderboard opinions, snapshot of Nov 2025. Do not claim "सर्वोत्तम".
- Kling 4.0 and Veo 3.1-in-India/free access: unconfirmed. Do not mention.
- Meta Vibes underlying model: unconfirmed (Midjourney claim search only).
- **Detection honesty:** SynthID only proves Google-AI origin; absence proves nothing. C2PA metadata can be stripped by screenshots/re-uploads (general; do not cite as sourced number). Gemini check limits are Google's today (90 s, 100 MB). No tip is a sure test; visual tells (garbled text, odd physics, very short cuts) fade as models improve, so advise: source, upload account, reverse-image-search a frame, wait before forwarding. Sources for tips are journalism, not primary (search only): https://www.popsci.com/diy/how-to-spot-ai-generated-video/ , https://www.techradar.com/ai-platforms-assistants/openai/can-we-really-tell-whats-made-by-sora-2-11-tips-to-help-spot-ai-generated-video
- India rule: label duties are on platforms, not on the viewer; do not promise "every AI video is now labelled". Label duration/size details unverified (draft 10% rule was dropped per Nishith Desai).
- Do not show or name real people/politicians in the fake-video example; use a neutral invented scene (dog on beach, cow on road).
- Veo is a paid-plan product (Google AI Pro in India per Jul 2025 post). Do not say "फुकट".
- Synthetic-content disclosure for our own video: AI voice/visuals; fill Studio "altered/synthetic" answer.

---

## 6. Viral Curiosity & Retention Triggers

**Personal stakes (next 12 months):** WhatsApp/Instagram forwards (election, fraud, "celebrity endorses scheme", relative "in trouble" voice+video) will be more convincing; knowing "check before forwarding" protects family money and reputation. Also: reels creators/small shops can make ads with AI tools; Indian rules now push platforms to label. (Wallet/phone/career: scam videos, ad costs, creator jobs.)

**3 Thumbnail / OST triggers (<=4 words):**
1. "कॅमेरा न वापरता व्हिडिओ!"
2. "२४ चित्रं = १ सेकंद"
3. "खरा की खोटा?"

**3 Mid-video re-hooks:**
- ~25% (after flip-book): "पण एक मोठी अडचण आहे: प्रत्येक चित्र स्वतंत्र बनवलं तर कुत्रा रंग बदलत राहतो!" (mystery: flicker problem, solved in beat 6).
- ~55% (after how it learned): "इतकं खरं दिसतं, तरी त्याला काच कशी फुटते हे माहीत नाही!" (twist: it guesses, glass example).
- ~80% (after sound/who): "आणि आता व्हिडिओ आवाजासकट येतो... मग खरं-खोटं ओळखायचं कसं?" (leads to watermark and check habit).

**Long-form expansion (8-12 min):** "AI व्हिडिओ आतून": noise -> latent video compression, spacetime patches, why clips are short (cost/compute), consistent characters, audio generation, a live demo of checking a clip with Gemini/SynthID and reverse-image-search, India's SGI rules, creator-economy and deepfake scam case studies (use only sourced cases), plus "Sora कशाला बंद झालं" (compute cost) as a business story. All needs fresh verification before use.

---

## 7. Gaps to re-check before final script
- Veo 3.1 / Flow availability and price in India today (not confirmed).
- Original text of the India Gazette notification for the SGI label wording (only law-firm analysis opened).
- Kling 3.0 original release (Bernama copy opened; GlobeNewswire 403).
- Frame rate figure needs a primary/basic source if the "२४ चित्रं" number stays (general knowledge now).


## Update 2026-12-14 (fact-check re-check)
Kling 4.0 launched 15 Oct 2026 with clips "up to 30 seconds in a single pass" (opened: https://bernama.com/en/press/news.php?id=2622471 ; Kling comparison https://kling.ai/blog/kling-4-vs-3 gives 3–30 s for 4.0 vs 3–15 s for 3.0). This supersedes the earlier "Kling 4.0 — do not use" note; the script uses Kling 4.0 = 30 s, attributed to Kling.
