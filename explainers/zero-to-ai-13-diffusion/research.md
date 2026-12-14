# Research: शून्य ते AI भाग १३ — "Diffusion — AI चित्र कसं काढतं?"

Checked: 2026-12-14 (December 2026). Pages marked "opened" were fetched in this session. Series context: parts 1-12 done (bits, gates, CPU, ML/gradient descent, neural nets, ChatGPT/tokens/embeddings/attention, LLM training, LoRA, RAG, agents, quantization, inference/KV cache). Part 4 = loss + gradient descent; part 6 = attention/transformer; part 7 = training loop, GPU scale.

Scope note: image generators change monthly. This research verifies the *method* (stable since 2020-2024) and dated papers/vendor posts. It does NOT rank "best" current image model. Say "आजचे अनेक मॉडेल्स" rather than naming a leader.

## 1. Core story (15 beats, ~2.5-3 min)

Simplest correct explanation: an image generator is a "noise-cleaner" trained on millions of images. Training: take a real picture, add noise in small steps until only static remains, and teach a network to guess the noise that was added. Generating: start from pure static, ask the network "what noise is here?", remove a little, repeat many times. The prompt steers each cleaning step. To make it cheap, all this happens in a small compressed "sketch" version of the image (latent), and a decoder blows it up at the end.

1. **Hook.** One question or number: a blank-TV-static screen becomes a picture from a sentence. "कोणतंही चित्र नसताना AI चित्र कसं काढतं?"
2. **Image = grid of numbers.** Callback to part 1/3: a picture is a grid of pixels, each a number (0-255 per colour). 512x512 colour image = 786,432 numbers (512x512x3, own arithmetic).
3. **Noise = TV static / रेडिओची खरखर.** Random numbers added to pixels. Add a little: picture still visible. Add lots: only static.
4. **Forward: ruin a picture step by step.** A clean photo to static in many small steps (DDPM used 1000 steps). Easy, needs no AI. Analogy: दुधात चहा/रंग ढवळणे उलट करता येत नाही, but each tiny step is small.
5. **Training = guess the noise.** Show the network a noisy picture and the step number; ask "तुम्ही कोणता noise मिसळला?". Score = difference between guess and real noise (a loss, part 4). Nudge weights (gradient descent, part 4/7). Repeat on millions of pictures.
6. **Reverse: start from pure static.** Generation = run it backwards: network predicts noise, subtract a bit, picture becomes slightly clearer; repeat. Like शिल्पकार दगडातून मूर्ती: ruins to shape step by step (alt analogy: ढगांमध्ये आकार शोधणे). Note: the network never "copies" a picture; it learned what removing noise looks like (see Pitfalls).
7. **Why is the result different each time?** Starting static is random (seed). Different static = different picture.
8. **Prompt steers it: text to numbers.** A text encoder (CLIP-style) turns the sentence into numbers (embeddings, part 6). The cleaning network looks at those numbers at every step via attention (cross-attention, part 6 callback).
9. **Guidance dial (classifier-free guidance).** Network guesses twice per step: once with the prompt, once without. Push the result further in the direction "prompt minus no-prompt". Higher dial = obeys prompt more, less variety. Analogy: मार्गदर्शक सांगतो "थोडं अजून उजवीकडे".
10. **Problem: pixels are too many.** 1000 steps on 786k numbers is slow/costly.
11. **Latent trick.** A VAE (autoencoder) squeezes the image: 512x512x3 becomes 64x64x4 = 16,384 numbers, ~48x fewer (SD v1 card + own arithmetic). Do the denoising in this small "sketch"; at the end a decoder paints it back to full size. Analogy: चित्राची छोटी रफ स्केच करून मग रंगवणे / ZIP फाइल उघडणे.
12. **Brain upgrade: U-Net to transformer.** Early models used a U-Net (DDPM, SD 1.x). Newer ones use a transformer on latent patches (DiT, 2022), same attention idea as part 6; scaling it gave better results. Recent models (SD3, FLUX) combine a transformer with "flow matching/rectified flow".
13. **Flow matching in one line.** Instead of a wobbly many-step path from noise to image, learn a straighter path (SD3 paper: "straight path"). Straighter = easier to take fewer steps. Keep to one line; do not do the maths.
14. **Fewer steps: distillation.** A slow "teacher" model teaches a "student" to jump in 1-4 steps. Stability AI: SDXL Turbo cut steps from 50 to 1; 512x512 image in 207 ms on an A100 (vendor claim). Callback part 12: inference speed matters; GPU does a whole grid at once (part 3/7 parallel).
15. **Honest limits + disclosure.** Hands/text historically weak (SD v1 card: "cannot render legible text"), training data copyright is being argued in courts (neutral), and realistic AI images may need an AI label on YouTube/India platforms. Fits with this very channel's own disclosure.
16. **Recap + outro (merge with 15 if too long).** Three analogies: static to picture (noise-cleaner), prompt = guide's directions, small sketch then enlarge (latent). CTA + callback to hook; tease part 14 (do not name a topic unless the owner decides).

(That is 16 beats; beats 12+13 can merge and 15+16 can split if the scriptwriter needs 14-15.)

## 2. Facts table

| Claim | Exact number / date | Source URL | Confidence |
|---|---|---|---|
| DDPM paper by Ho, Jain, Abbeel; first submitted | 19 Jun 2020 (v1); v2 16 Dec 2020 | https://arxiv.org/abs/2006.11239 (opened) | high |
| DDPM used T = 1000 diffusion steps "for all experiments" | T = 1000 | https://ar5iv.labs.arxiv.org/html/2006.11239 (opened); paper: https://arxiv.org/abs/2006.11239 | high |
| DDPM noise schedule: variance rises linearly | beta_1 = 1e-4 to beta_T = 0.02 | https://ar5iv.labs.arxiv.org/html/2006.11239 (opened) | high (do not show on screen) |
| DDPM trains a network to predict the noise (epsilon); simplified loss is squared error between true and predicted noise | L_simple, t uniform in 1..T | https://ar5iv.labs.arxiv.org/html/2006.11239 (opened) | high |
| DDPM network is a U-Net backbone with self-attention at 16x16 resolution | U-Net | https://ar5iv.labs.arxiv.org/html/2006.11239 (opened) | high |
| DDPM headline result | FID 3.17, Inception score 9.46 on unconditional CIFAR-10 | https://arxiv.org/abs/2006.11239 (opened) | high (skip in video; too technical) |
| DDPM sampling needs ~1000 network evaluations ("as many network evaluations as earlier work") | 1000 | https://ar5iv.labs.arxiv.org/html/2006.11239 (opened) | high |
| DDIM (Song, Meng, Ermon): same training, faster sampling, "10x to 50x faster in wall-clock time" than DDPM | submitted 6 Oct 2020; ICLR 2021 | https://arxiv.org/abs/2010.02502 (opened) | high |
| CLIP: image-text model trained on 400 million (image, text) pairs from the internet | 400 million; submitted 26 Feb 2021 | https://arxiv.org/abs/2103.00020 (opened) | high |
| Stable Diffusion v1-4 text prompts encoded by a fixed pretrained CLIP ViT-L/14 text encoder | ViT-L/14 | https://huggingface.co/CompVis/stable-diffusion-v1-4 (opened) | high |
| Classifier-free guidance: jointly train conditional and unconditional model, combine their score estimates; no separate classifier needed | Ho & Salimans, submitted 26 Jul 2022 | https://arxiv.org/abs/2207.12598 (opened) | high |
| Latent Diffusion (Rombach, Blattmann, Lorenz, Esser, Ommer): train diffusion in latent space of a pretrained autoencoder; cross-attention for text; "far less compute" than pixel space; CVPR 2022 | submitted 20 Dec 2021; v2 13 Apr 2022 | https://arxiv.org/abs/2112.10752 (opened) | high |
| LDM paper: downsampling factors f in {1,2,4,8,16,32} compared; "LDM-4 and -8 offer the best conditions" for quality | f = 4 and 8 best | https://ar5iv.labs.arxiv.org/html/2112.10752 (opened) | high |
| LDM paper: pixel-space diffusion training often takes hundreds of GPU days (cites 150-1000 V100 days for ADM) | 150-1000 V100 days | https://ar5iv.labs.arxiv.org/html/2112.10752 (opened) | med (fetch summarised; paper text paraphrased, verify quote before on-screen use) |
| LDM paper: on LSUN-Bedrooms close to ADM with half the parameters and 4x fewer training resources | 0.5x params, 4x less | https://ar5iv.labs.arxiv.org/html/2112.10752 (opened) | med |
| SD v1 autoencoder: "relative downsampling factor of 8"; image HxWx3 becomes latent H/8 x W/8 x 4; so 512x512 becomes 64x64x4 | f = 8, 4 channels | https://huggingface.co/CompVis/stable-diffusion-v1-4 (opened) | high |
| Derived: 512x512x3 = 786,432 numbers vs 64x64x4 = 16,384 numbers, ratio 48 | 786,432 / 16,384 = 48 | own arithmetic from the two lines above | high (label "~48 पट कमी") |
| SD v1 model card: trained on LAION-2B (en) and subsets; v1-4 fine-tuned 225k steps on laion-aesthetics v2 5+ at 512x512 | 225k steps | https://huggingface.co/CompVis/stable-diffusion-v1-4 (opened) | high |
| SD v1 model card limitations: "cannot render legible text"; faces/people may not be generated properly; can reinforce social biases (data mostly English, Western-centric) | n/a | https://huggingface.co/CompVis/stable-diffusion-v1-4 (opened) | high (applies to v1.x; do not generalise to all models) |
| Stable Diffusion public release (weights + code) | 22 Aug 2022 (Stability AI, with LMU Munich and Runway) | https://petapixel.com/2022/08/23/open-source-ai-image-generator-stable-diffusion-released-to-the-public/ ; https://simonwillison.net/2022/Aug/22/stable-diffusion-public-release/ (both appeared in search results, not individually opened) | med (date agrees across results; secondary sources) |
| DiT (Peebles & Xie): latent diffusion with a transformer on latent patches instead of U-Net; more compute gives lower FID; DiT-XL/2 FID 2.27 at 256x256 ImageNet | submitted 19 Dec 2022; v2 2 Mar 2023 | https://arxiv.org/abs/2212.09748 (opened) | high |
| Flow Matching (Lipman et al.): simulation-free training of continuous normalizing flows; includes diffusion paths as special case; Optimal-Transport path trains/samples faster | submitted 6 Oct 2022; v2 8 Feb 2023 | https://arxiv.org/abs/2210.02747 (opened) | high |
| SD3 paper "Scaling Rectified Flow Transformers for High-Resolution Image Synthesis": rectified flow connects data and noise on a straight path; new transformer with separate weights for image and text tokens; better text understanding/typography reported | submitted 5 Mar 2024 | https://arxiv.org/abs/2403.03206 (opened) | high for paper; the abstract does not literally say "this is the SD3 model" (title/authors from Stability AI team) -> say "SD3 च्या संशोधन पेपरनुसार" |
| FLUX.1 announcement: three models [pro], [dev], [schnell]; public models scaled to 12B parameters; hybrid multimodal + parallel diffusion transformer blocks; trained with flow matching; schnell is Apache 2.0 | 1 Aug 2024, Black Forest Labs | https://bfl.ai/announcements/24-08-01-bfl (opened) | high (vendor claim) |
| FLUX.1 [schnell] makes images in 1-4 steps | 1-4 steps | NVIDIA NIM listing via search (https://docs.api.nvidia.com/nim/reference/black-forest-labs-flux_1-schnell.md); BFL page itself did NOT state step count | med (secondary, vendor-adjacent) |
| LCM (Luo et al.): few-step inference, 2-4 steps for a 768x768 model; ~32 A100 GPU-hours to distil | submitted 6 Oct 2023 | https://arxiv.org/abs/2310.04378 (opened) | high |
| ADD / SDXL Turbo paper: distillation to 1-4 steps; at 4 steps reaches SDXL quality (authors' claim); 1 step beats LCM and GANs in their tests | submitted 28 Nov 2023 | https://arxiv.org/abs/2311.17042 (opened) | high (authors' claim) |
| Stability AI on SDXL Turbo: step count reduced "from 50 to just one"; 512x512 image in 207 ms on an A100 (fp16), of which one U-Net pass = 67 ms; non-commercial research licence, not yet for commercial use | published "Nov 28" (2023, consistent with arXiv date) | http://stability.ai/news-updates/stability-ai-sdxl-turbo (opened) | high (vendor claim, attribute: "स्टेबिलिटी एआयच्या मते") |
| Getty Images v Stability AI (UK High Court): judgment 4 Nov 2025; court largely ruled for Stability; held Stable Diffusion model is not an "infringing copy" because it does not store/reproduce copyright works; Getty won only a limited trade-mark point (watermarks in some outputs on older versions); training-legality question not settled; Getty continues US case | 4-5 Nov 2025 | https://www.judiciary.uk/judgments/getty-images-v-stability-ai/ (search result, primary, not opened); summaries: https://www.dlapiper.com/insights/publications/2025/11/getty-images-v-stability-ai-the-uk-high-court-decision-offers-guidance-but-critical-questions-on-ai ; https://www.theregister.com/2025/11/04/uk_court_getty_stability_ai/ | med (summary from search results; I did not check for an appeal; verify before naming) |
| India: IT (Intermediary Guidelines and Digital Media Ethics Code) Amendment Rules 2026 notified 10 Feb 2026, effective 20 Feb 2026; define "synthetically generated information"; require prominent labelling and user declarations on platforms; good-faith exclusions; sources differ on exact takedown windows | notified 10 Feb 2026; in force 20 Feb 2026 | https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10 ; https://chambers.com/articles/government-notifies-information-technology-amendment-rules-2026 (search results, not opened) | med (law-firm/press summaries; check Gazette text; do not state takedown hours) |
| YouTube asks creators to disclose realistic content made/altered with AI (real person appearing to do/say something; altered real event/place; realistic scene that never happened). Animation / clearly unrealistic content and productivity uses (scripts, captions) do not need it. Disclosure via "Altered content / AI use" setting in YouTube Studio | policy page, current as of search 2026-12-14 | https://support.google.com/youtube/answer/14328491 (page failed to open here; wording from search summary; blog: https://blog.youtube/news-and-events/disclosing-ai-generated-content/) | med (re-open the page before the claim is scripted) |

Not found / not verified (do NOT state as fact): SD v1 default sampler step count (commonly 50 in tools, but no source opened); SD3's exact text encoders; SD3 or FLUX step counts for the full models; any "best image model" ranking; the exact size of training sets for current frontier models; LAION-5B figures (only LAION-2B(en) opened).

## 3. Hook angles (Marathi, each ≤ 12 words)

1. Surprising number: "५१२ × ५१२ चित्र, आणि सुरुवात फक्त खरखर!" (also usable: "१००० पायऱ्यांत खरखरीतून चित्र!")
2. Contradiction: "AI कधी चित्र पाहतच नाही, तरी चित्र काढतं!" (careful: it was trained on images; safer: "AI ला कॅमेरा नाही, तरी फोटो बनवतं!")
3. Direct question: "फक्त खरखरीतून AI चित्र कसं काढतं?"

(Keep Devanagari digits in Kalam headlines: १०००, ५१२. Latin digits are fine in captions only if the style allows.)

## 4. Visual ideas per beat (canvas-drawable)

1. Hook: full-screen animated static grid (seeded random, deterministic per frame); cross-fade/dissolve into a simple cartoon picture (sun + hill) as a typed prompt line appears below.
2. Pixel grid: zoom into a 8x8 cartoon picture; each cell shows a number; counter "५१२ × ५१२ × ३ = ७,८६,४३२ आकडे".
3. Slider "noise: 0% to 100%" over the cartoon; at 0 clear, at 100 pure static; side-by-side three frames.
4. Forward film strip: 5 frames left to right with arrows, step counter ticking 0 to १००० (counter_stat).
5. Network box ("जाळं") takes (noisy picture + step number) and outputs a noise picture; below, a "difference = loss" bar shrinking over training epochs (callback gradient-descent downhill ball from part 4).
6. Reverse: the same film strip run right-to-left, counter counting down १००० to ०; a hand "बिनकामाचा खरखर पुसतोय" erasing static.
7. Seed dice: three different static grids give three different pictures (e.g. sun / moon / house).
8. Text path: sentence "टोपी घातलेली मांजर" to chips/tokens to number bars (embedding), arrow into the network box (attention arrows from part 6).
9. Two boxes per step: "प्रॉम्प्ट सह" and "प्रॉम्प्ट शिवाय"; subtract; dial slider labelled "मार्गदर्शन" with preview showing obeys more / more samey.
10. Heavy picture: big grid of 786k dots with a "१००० वेळा" stamp and a sweating clock/GPU.
11. Compression: big picture to funnel (encoder) to small 64x64 box "४८ पट लहान" to network loop to funnel opening (decoder) to big picture. Show two bars: 786,432 vs 16,384.
12. Network swap: brick labelled "U-Net" replaced by brick "ट्रान्सफॉर्मर" (same block shape as part 6), picture cut into patches (grid of tiles).
13. Two paths from static to image: curvy zig-zag path with many dots vs a straight line with few dots.
14. Step counter race: "५० पायऱ्या" vs "१ पायरी"; stopwatch "२०७ ms" (vendor claim, attribute) and a GPU icon with thousands of tiny cells working in parallel.
15. Three small cards: "हात/अक्षरं चुकू शकतात", "ट्रेनिंग डेटा: वाद/खटले चालू", "खरं वाटणारं AI चित्र = लेबल लावा". Badge "AI-generated".
16. Recap list of three analogies with icons; callback to hook static, dissolve to picture.

## 5. Pitfalls (do NOT claim)

- Do NOT say the AI "searches the internet" or "cuts and pastes" training images. Diffusion generates from learned patterns. But also do NOT say it can never reproduce training images: researchers have reported memorisation in some cases (not sourced here; stay general: "तो नक्कल करत नाही, पण वाद आहेत").
- Do NOT say copyright is settled either way. Neutral wording: UK court (Nov 2025) ruled for Stability on the model-as-copy question, left training legality open, Getty's US case continues; other cases exist (not researched here). Attribute: "न्यायालयाच्या निर्णयानुसार".
- Do NOT say "DDPM = 1000 steps" is how today's apps work. Today's tools typically use far fewer steps (distilled models 1-4 steps; others tens), but I did not verify a specific current default.
- Do NOT claim "SDXL Turbo is the fastest" or "FLUX is the best". These are vendor claims, dated 2023/2024; newer models may exist (December 2026).
- Do NOT say SD3/FLUX "are not diffusion". Flow matching/rectified flow is a related training formulation (diffusion paths are a special case per the Flow Matching paper); say "diffusion चेच नवे रूप".
- Do NOT claim the network "removes noise" in a literal single-shot way; it predicts the noise, and the sampler subtracts a part of it each step.
- Do NOT say hands/text are still always broken. SD v1 card says "cannot render legible text"; the SD3 paper reports better typography. Use "सुरुवातीच्या मॉडेल्समध्ये".
- Do NOT say "latent = zip/compressed file you can open". It is a learned compression (lossy), an analogy only; keep "४८ पट" tied to the 512x512 SD v1 case (f = 8, 4 channels); other models use other factors.
- Do NOT say CLIP generates pictures; it only turns text into numbers (and was trained on 400M image-text pairs). Newer models may use other text encoders (not verified here).
- Do NOT show maths (alpha-bar, beta). Do NOT give GPU-hours or training-cost figures for SD (not verified).
- Do NOT call the AI legal/illegal in India. Describe: platforms must label "synthetically generated" realistic content under 2026 IT rules (summary-level, verify), and YouTube asks creators to disclose realistic AI content. Animation/clearly unreal cartoons usually don't need the label; this channel's cartoon explainer is an animation, but check YouTube Studio answers per the publishing-safety rule.
- Latin 5 looks like ऽ in the Kalam headline font; use Devanagari digits there.
- "Stable Diffusion" is the name of one model family; do not use it for all AI image tools.

## 6. Viral Curiosity and Retention Triggers

**Personal stakes (next 12 months):** The viewer's phone camera/photo apps, WhatsApp forwards, Instagram/YouTube feeds and even exam/job portfolios now mix AI-generated images. Knowing how it works helps spot fakes (and see why labels exist: India's 2026 IT rules, YouTube disclosure). Phone/laptop apps already offer "text to image"; creators/designers use it for posters, thumbnails, school projects. Also hints career angle: prompt-to-image tools are part of many design/marketing jobs (general statement; no number claimed).

**3 thumbnail / OST triggers (≤ 4 words):**
1. "खरखरीतून चित्र!"
2. "१००० पायऱ्या → १!"
3. "AI चं रहस्य"

**3 mid-video re-hooks:**
- ~25% (after beat 4/5): "पण जाळ्याला खरखरीतून चित्र परत आणायला शिकवायचं कसं? उत्तर: ते फक्त noise ओळखायला शिकतं." (mystery: how can guessing noise draw a cat?)
- ~55% (beat 9/10): "पण हे १००० वेळा केलं तर संगणक थकेल; मग कंपन्यांनी काय युक्ती केली?" (open loop to the latent trick, ४८ पट)
- ~80% (beat 13/14): "आता तर फक्त १ पायरी पुरते, आणि १ सेकंदापेक्षा कमी वेळात चित्र!" (reveal the distillation number, attributed) then a final twist: "पण या चित्राला खरं म्हणायचं की खोटं?" to lead into labels.

**Long-form expansion (8-12 min):** "Stable Diffusion आतून: VAE, U-Net, CLIP आणि sampler" with a live code walk-through (run a small open diffusion model, change seed/steps/guidance scale and show the picture changing); sections: forward noise maths without formulas, training a tiny diffusion model on handwritten digits, guidance scale experiment, latent space interpolation, distillation (1-step vs 50-step comparison), plus LoRA tie-in (part 8: fine-tuning style on images) and a segment on deepfakes/labels/copyright with neutral, sourced cases.

## 7. Link-backs to earlier parts (for the scriptwriter)

- Part 1/3: image is grid of numbers; GPU does thousands of cells in parallel (denoising a whole grid at once).
- Part 4: "guess, score, nudge" = loss + gradient descent. Here the thing guessed is the noise; loss = squared difference (DDPM L_simple).
- Part 5: network = layers of weights; this one is a U-Net or transformer.
- Part 6: embeddings turn the prompt into numbers; attention lets the picture-network look at those numbers; DiT uses the same transformer idea on image patches.
- Part 7: training loop repeated on huge data; compute-heavy.
- Part 8 (LoRA): the same small-add-on fine-tuning is widely used on image models (do not claim specifics without a source).
- Part 11/12: fewer steps = quicker inference; distillation is like a student model taking big jumps (quantization/inference optimisation family).

## 8. Source list (all https)

- https://arxiv.org/abs/2006.11239 (DDPM) and https://ar5iv.labs.arxiv.org/html/2006.11239
- https://arxiv.org/abs/2010.02502 (DDIM)
- https://arxiv.org/abs/2103.00020 (CLIP)
- https://arxiv.org/abs/2207.12598 (classifier-free guidance)
- https://arxiv.org/abs/2112.10752 (latent diffusion) and https://ar5iv.labs.arxiv.org/html/2112.10752
- https://huggingface.co/CompVis/stable-diffusion-v1-4 (SD v1-4 model card)
- https://arxiv.org/abs/2212.09748 (DiT)
- https://arxiv.org/abs/2210.02747 (flow matching)
- https://arxiv.org/abs/2403.03206 (SD3 / rectified flow transformers)
- https://bfl.ai/announcements/24-08-01-bfl (FLUX.1)
- https://arxiv.org/abs/2310.04378 (LCM)
- https://arxiv.org/abs/2311.17042 (ADD / SDXL Turbo)
- http://stability.ai/news-updates/stability-ai-sdxl-turbo (vendor post; http as redirected, canonical is https://stability.ai/news-updates/stability-ai-sdxl-turbo)
- https://www.judiciary.uk/judgments/getty-images-v-stability-ai/
- https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10
- https://support.google.com/youtube/answer/14328491

## Everyday AI image tools (checked December 2026)

Checked: 2026-12-14. Purpose: owner feedback said the episode does not connect to the AI that ordinary people use daily. Method: vendor pages were opened with WebFetch where noted ("opened"); lines marked "search" come from search-result summaries only and must be re-opened before any on-screen claim. Vendor pages for Midjourney, Canva (Craft newsroom), DeepMind Veo model card and Meta's own pages failed or were not opened.

**Golden rule for the script:** the *method* we teach (noise to picture, prompt steering, latent, fewer steps) is confirmed for the open Stable Diffusion/FLUX family and for Meta's 2023 Emu paper. For most popular consumer apps the vendor has NOT said how the image is made. Never say "ही सगळी ॲप्स diffusion वापरतात". Say "diffusion ही मुख्य कल्पना आहे; प्रत्येक ॲपने नेमकं काय वापरलं ते कंपन्या सांगत नाहीत".

### A. Tools, what is confirmed about HOW they work, and dates

| Tool (what ordinary users touch) | Latest dated fact | How it works, per vendor | Verdict | Source URL | Confidence |
|---|---|---|---|---|---|
| ChatGPT image generation (GPT-4o image gen) | Launched 25 Mar 2025 as default image generator in ChatGPT for Plus, Pro, Team and Free users | Page says "a natively multimodal model" and "image generation is now native to GPT-4o"; "trained on the joint distribution of online images and text". The page text does not state autoregressive or diffusion for the image step (a whiteboard picture on the page shows both words; that is a sketch, not a spec). Separate GPT-4o system card (8 Aug 2024): "GPT-4o is an autoregressive omni model" and "trained end-to-end across text, vision, and audio". I could NOT find the word "autoregressive" in the text of the 25 Mar 2025 image addendum when opened; do not quote it for the image step | GPT-4o as a whole: officially "autoregressive omni model". Image-decoding step: **not stated in text -> undisclosed. Do NOT claim diffusion for ChatGPT.** | https://openai.com/index/introducing-4o-image-generation/ (opened); https://openai.com/index/gpt-4o-system-card/ (opened); https://openai.com/index/gpt-4o-image-generation-system-card-addendum/ (opened, only date confirmed) | high for quotes, high that image step is not spelled out |
| ChatGPT Images 2.5 (newest OpenAI image model; API names GPT-Image-2.5 "Sunburst" and "Flare") | 8 Sep 2026; rolling out in ChatGPT, ChatGPT Work and Codex "across all tiers" | Architecture not stated. Says it "continue[s] to use C2PA metadata and invisible watermarking" | **Undisclosed** | https://openai.com/index/introducing-chatgpt-images-2-5/ (opened) | high |
| Google Gemini "Nano Banana" (Gemini 2.5 Flash Image) | 26 Aug 2025 blog; "visible watermark" plus invisible SynthID on images made or edited in the Gemini app | Architecture not described; Google's docs call it "Gemini's native image generation capabilities" | **Undisclosed** (native to Gemini; not a stated diffusion model) | https://blog.google/products/gemini/updated-image-editing-model/ (opened); https://aistudio.google.com/docs/image-generation (opened, first 100k characters) | high |
| Nano Banana Pro (Gemini 3 Pro Image) | 20 Nov 2025; "Built on Gemini 3 Pro"; SynthID check: upload an image to the Gemini app and ask if Google AI made it; free and Pro users keep the visible "Gemini sparkle" watermark, Ultra and AI Studio outputs do not | No architecture details | **Undisclosed** | https://blog.google/technology/ai/nano-banana-pro/ (opened) | high |
| Nano Banana 2 (Gemini 3.1 Flash Image) | 26 Feb 2026; replaces Pro in the Gemini app; in Search AI Mode and Lens (141 new countries, 8 more languages); default in Flow, free; SynthID plus C2PA Content Credentials; SynthID check in Gemini app used "over 20 million times" since November (Google's number) | Not stated; "high-speed intelligence of Gemini Flash". Speed only qualitative ("lightning-fast"); no seconds given | **Undisclosed** | https://blog.google/innovation-and-ai/technology/ai/nano-banana-2/ (opened) | high |
| Nano Banana 3 (newest Google image model) | 8 Dec 2026 (page updated 9 Dec); "rolling out globally", 18+ in certain products; object-level edits, layers, native 1K and 2K with 4K and 8K upscaling; every image carries SynthID and C2PA Content Credentials; origin check in Gemini app, Search, Gemini in Chrome. Page names no country (India not confirmed) and gives no speed claim | Architecture not described | **Undisclosed**. Announced 6 days before this check; confirm availability in India before naming | https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/ (opened) | high for dates, med for India availability (unknown) |
| Meta AI in WhatsApp / Instagram / Messenger ("Imagine", "Imagine Me") | "Imagine Me" reached India Jul 2025 (search, Deccan Herald etc., not opened); Hindi support was first on WhatsApp (search). Meta's help page says images and videos ("vibes") can be generated in Meta AI and the Vibes feed; Marathi version of that page says Meta AI and Vibes app/website are not yet available everywhere | Meta's research paper "Emu" (27 Sep 2023): "We pre-train a latent diffusion model". Press (2024) linked Meta AI Imagine to Emu. Meta has not been opened here saying what its 2026 consumer feature uses | Emu paper = latent diffusion (confirmed). **Current Meta AI model: unverified; say "मेटाच्या संशोधनात diffusion वापरलं होतं", not "WhatsApp वर diffusion चालतं"** | https://arxiv.org/abs/2309.15807 (opened); https://www.meta.com/mr-in/help/artificial-intelligence/1337455336906126/ (search) ; https://www.deccanherald.com/technology/meta-brings-gen-ai-imagine-me-feature-to-whatsapp-instagram-facebook-messenger-in-india-3634899 (403, search only) | high for paper; low for current product |
| Midjourney | Per one secondary source summary: V7 alpha 3 Apr 2025; V8 alpha 17 Mar 2026; V8.1 14 Apr 2026; V8.2 default from 24 Jul 2026. Midjourney's own updates page and docs could not be read (403 / empty) | Architecture undisclosed in anything opened | **Undisclosed**. Do not state a version or date on screen | https://wavespeed.ai/blog/posts/what-is-midjourney-v8-features-pricing-how-to-use-2026 (search, third party) | low |
| Adobe Firefly | Firefly Image Model 5 announced at Adobe MAX 28 Oct 2025 (public beta); native 4 MP; "Prompt to Edit" also with partner models from Black Forest Labs, Google and OpenAI. Adobe's training-data summary lists over 1 billion images (search summary) | Gizmodo (2023): Adobe did not name the diffusion model; no Adobe paper found for the later models | **Undisclosed** (older press called the first model similar to Stable Diffusion/DALL-E 2) | https://news.adobe.com/news/2025/10/adobe-max-2025-firefly ; https://www.adobe.com/cc-shared/assets/pdf/trust-center/ungated/whitepapers/creative-cloud/adobe-firefly-image-model-5-training-set.pdf (both search results, not opened) | med |
| Canva (Magic Media, Dream Lab, "Canva Craft") | Canva Craft = Canva's first in-house image model (search summaries, 2026; exact date not captured); other partner models stay available | Architecture not verified (Canva newsroom page failed to open) | **Undisclosed / unverified** | https://www.canva.com/newsroom/news/canva-craft/ (search only) | low |
| Microsoft Copilot / Bing Image Creator / Designer | MAI-Image-1 announced 13 Oct 2025, updated 4 Nov 2025; option in Bing Image Creator beside DALL-E 3 and GPT-4o; "our first image generation model developed entirely in-house" | No architecture details; speed only comparative ("speed and quality") | **Undisclosed**. Designer integration reported by one source only; skip | https://microsoft.ai/news/introducing-mai-image-1-debuting-in-the-top-10-on-lmarena/ (opened) | high |
| Apple Image Playground (iPhone/Mac) | WWDC26 session: new generative model "runs on Private Cloud Compute", "data is never stored or shared, even with Apple" (Apple's wording) | Word "diffusion" not used; no watermark/C2PA statement on that page | **Undisclosed**. Note: not on-device per that session | https://developer.apple.com/videos/play/wwdc2026/375/ (opened) | high |
| Samsung Galaxy AI (Sketch, Generative Edit) | Galaxy S25 supports C2PA Content Credentials for AI edits (Jan 2025, search); Samsung said S26 labels AI-created or heavily edited images in Photos (Feb 2026, search); a "show visible AI watermark" toggle is only in beta strings, not shipped | Not applicable / undisclosed | Label facts only; the toggle is a rumour from code strings -> do NOT mention | https://techcrunch.com/2025/01/22/samsung-unpacked-samsungs-galaxy-s25-will-support-content-credentials-to-identify-ai-generated-images ; https://www.techtimes.com/articles/314844/20260226/samsungs-galaxy-s26-will-auto-tag-aigenerated-photos-new-label-help-curb-deepfakes.htm (search only) | med |
| Google Pixel | Not verified this round (no Pixel result found). Skip unless re-searched | n/a | n/a | n/a | n/a |
| Grok (X) | MeitY notice to X, 2 Jan 2026, about Grok-made obscene images of real people; X later restricted features (search summaries; reports say about 3,500 images removed and about 600 accounts barred in India, figures from press, not opened) | Architecture not found | **Undisclosed. Recommend NOT featuring** (sexual-deepfake controversy, unsafe for a teen-friendly explainer) | https://www.indiatvnews.com/technology/news/x-restricts-grok-image-generation-after-backlash-over-obscene-deepfakes-2026-01-15-1026022 ; https://techpolicy.press/india-cautiously-locks-horns-with-x-over-grok-undressing-controversy (search only) | med |
| Veo (Google video) | Veo 3 reached India 3 Jul 2025 via Google AI Pro subscription; 8-second videos with sound; invisible SynthID plus a visible watermark on videos made from photos. Veo 3.1 launched Oct 2025; Veo 3.1 "Ingredients to Video" added vertical 9:16 (India availability of 3.1 not confirmed) | India blog gives no architecture. DeepMind model card did not load | **Undisclosed in what I opened** | https://blog.google/intl/en-in/company-news/technology/veo-3-launches-in-india/ (opened); https://blog.google/innovation-and-ai/technology/ai/veo-3-1-ingredients-to-video/ (search) | high for Veo 3 India; med for 3.1 |
| Sora (OpenAI video) | OpenAI said on 24 Mar 2026 it is discontinuing the Sora app and API (many outlets; Axios page returned 403; exact switch-off date not found). Sora app launched 30 Sep 2025 in US/Canada first; I found no India launch | n/a | **Do not present Sora as an available tool.** Past tense only, or skip | https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app ; https://engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html (search only) | med-high |
| Kling (Kuaishou video) | Kling 3.0 announced about 4-5 Feb 2026 (press release dated 5 Feb 2026); India availability not found | Kling's own llms.txt reportedly says "diffusion transformer (DiT)"; other sources repeat it; "architecture details are not public" | **Diffusion transformer per vendor listing (med)** — only video tool with a vendor-stated DiT; re-open kling.ai page before use | https://www.globenewswire.com/news-release/2026/02/05/3232837/0/en/Kling-AI-Launches-3-0-Model-Ushering-in-an-Era-Where-Everyone-Can-Be-a-Director.html ; https://kling.ai/llms.txt (search only) | med |
| Open models (Stable Diffusion, FLUX, SDXL Turbo) | See sections 2 above | Diffusion / flow matching confirmed by papers and vendor posts | **Confirmed**; these are not the apps most Indians open daily, but they are the best *teaching* examples | (section 2 URLs) | high |

**Net summary for the script:** confirmed diffusion/flow-matching = Stable Diffusion, FLUX, SDXL Turbo, Meta's Emu research (2023) and (med) Kling. NOT confirmed (vendor does not say) = ChatGPT images, Gemini/Nano Banana, Midjourney, Firefly, Canva Craft, Copilot MAI-Image-1, Apple Image Playground, Veo, Grok. GPT-4o's text/omni model is officially "autoregressive", so ChatGPT is the one app we can explicitly say is NOT described as plain diffusion.

### B. Viral everyday uses in India (dated)

| Claim | Date / number | Source URL | Confidence |
|---|---|---|---|
| ChatGPT's GPT-4o image generation opened to free users; "Ghibli-style" images went viral. Altman posted on X that ChatGPT added "one million users in the last hour" (compared with 5 days for its launch) | Image gen launch 25 Mar 2025; Altman post 31 Mar 2025 (some outlets say 1 Apr) | https://www.businesstoday.in/technology/news/story/chatgpt-added-one-million-users-in-last-hour-openai-ceo-sam-altman-tweets-as-ghibli-style-ai-art-goes-viral-470053-2025-04-01 ; https://fortune.com/2025/04/01/sam-altman-chatgpt-signups-soar-hayao-miyazaki-image-generation-feature/ (search results, not opened) | med-high |
| OpenAI's Lightcap: India became ChatGPT's fastest-growing market; 130 million users made over 700 million images in the first week | Early Apr 2025 | https://yourstory.com/2025/04/india-is-now-fastest-growing-market-for-chatgpt-amidst-viral-ghibli-trend- (search summary, not opened) | med (re-open before using the numbers) |
| Government of India shared Ghibli-style pictures of PM Modi; Altman reshared | ~1 Apr 2025 | same search results as above | low-med (skip) |
| Nano Banana: "way over 500 million images" globally since launch, as of 8 Sep 2025 (Google's number); India "one of the top countries"; trends listed: figurines, 90s-style retro portraits, B/W portraits, giant statues, hairstyle try-ons, age progression, photo restoration. Google's India post does NOT mention sarees | Post dated 12 Sep 2025 | https://blog.google/intl/en-in/company-news/india-goes-bananas-for-google-gemini/ (opened) | high |
| TechCrunch: India Gemini downloads 15.2 million Jan-Aug 2025 (US 9.8 million), average 1.9 million a month; daily installs 55,000 on 1 Sep to 414,000 on 13 Sep 2025 (+667%); retro 1990s-Bollywood-style portraits in traditional attire = the "AI saree" trend; Google's David Sharon: "This trend is local to India"; figurine trend started in Thailand, went to Indonesia, then global after India (all Appfigures-based, attributed to TechCrunch) | 17 Sep 2025 | https://techcrunch.com/2025/09/17/india-leads-the-way-on-googles-nano-banana-with-a-local-creative-twist (opened) | high (attribute: "TechCrunch/Appfigures नुसार") |
| Safety/privacy warnings: a Jalandhar Rural Police advisory said the Gemini app uses uploaded photos for AI training; IPS officer VC Sajjanar warned about fake sites/scams; Google said Nano Banana models do not use user data for training (per press summary) and that it uses SynthID. **Sources disagree on training use; I did not find Google's own page for this, nor a MeitY/I4C advisory** | Sep-Oct 2025 | https://oecd.ai/en/incidents/2025-09-15-5fb8 ; https://www.latestly.com/technology/google-gemini-nano-banana-ai-saree-trend-safe-or-unsafe-for-those-uploading-their-pictures-online-police-and-experts-warn-of-data-leak-7112921.html/amp ; https://www.newsx.com/tech-and-auto/google-gemini-responds-to-safety-concerns-as-banana-saree-trend-goes-viral-know-what-company-said-73470 (opened: Google quote only "listening, transparent, limiting harmful outputs"; no training statement) | med; training question unresolved |
| Reported incident: a user said Gemini added a mole not in her selfie (single user claim in press; unverified) | Sep 2025 | https://www.freepressjournal.in/tech/indian-instagram-users-creepy-experience-with-google-gemini-nano-banana-ai-saree-trend-goes-viral-watch-video (search) | low (do not use) |
| India IT Rules amendment on "synthetically generated information" labelling, effective 20 Feb 2026 | see section 2 | see section 2 | med |

### C. Labels and watermarks people actually see (all vendor-stated)

| Fact | Date | Source | Confidence |
|---|---|---|---|
| OpenAI: "All generated images come with C2PA metadata, which will identify an image as coming from GPT-4o" | 25 Mar 2025 | https://openai.com/index/introducing-4o-image-generation/ (opened) | high |
| OpenAI Images 2.5: continues to use C2PA metadata and invisible watermarking | 8 Sep 2026 | https://openai.com/index/introducing-chatgpt-images-2-5/ (opened) | high |
| Google: Gemini app images carry a visible watermark plus invisible SynthID (Aug 2025). Nano Banana Pro: users can upload an image to Gemini and ask whether Google AI made it (20 Nov 2025). Free/Pro users keep the visible sparkle; Ultra and AI Studio do not | 2025 | links in table A | high |
| Google Nano Banana 2 / 3: SynthID plus C2PA Content Credentials; check in Gemini app (and Search, Chrome for NB3) | 26 Feb 2026 / 8 Dec 2026 | links in table A | high |
| Apple Image Playground page says nothing about watermark or C2PA | 2026 | https://developer.apple.com/videos/play/wwdc2026/375/ (opened) | high (absence only on that page) |
| Limit: C2PA metadata and watermarks can be stripped or faked; an AI-detection CEO said so in press; Samsung coverage notes C2PA can be easily removed | 2025-26 | https://www.newsx.com/... (above); https://techtimes link (above) | med. Safe line: "लेबल नसणं म्हणजे चित्र खरं असा अर्थ नाही" |

### D. Speed the viewer experiences (vendor-stated only)

- OpenAI, 25 Mar 2025: GPT-4o images "take longer to render, often up to one minute" (opened).
- OpenAI, 8 Sep 2026: Images 2.5 "reduced image generation latency by up to 50% compared with Images 2.0"; API Flare "50% lower latency" than GPT-Image-2 (OpenAI's own comparison, opened). No absolute seconds given.
- Google Nano Banana 2 (26 Feb 2026) and 3 (8 Dec 2026): no seconds or step counts. Nano Banana 2 Lite described as "the fastest and cheapest Gemini image model" (docs; qualitative).
- Microsoft MAI-Image-1: "speed and quality" only (qualitative).
- Veo 3: 8-second clips with sound (Google India post).
- Step counts for any consumer app: **none published**. The only numbers we have are from open/research models in section 2 (DDPM 1000 steps; SDXL Turbo 1 step, 207 ms on an A100, Stability AI's claim; FLUX schnell 1-4 steps, NVIDIA listing). Say "अशा युक्त्यांमुळे आता काही सेकंदात चित्र येतं" and attribute the numbers to those models, never to ChatGPT/Gemini.

### E. Three new hook angles tied to everyday tools (Marathi, each ≤ 12 words)

1. Question: "तुमचा Ghibli फोटो खरखरीतून कसा तयार झाला?" (Ghibli trend is ChatGPT; this hook is a teaser only, and the body must say ChatGPT's exact method is not disclosed; safer variant: "AI चित्र काढतं तेव्हा आत काय घडतं?")
2. Surprising number: "५० कोटी AI चित्रं, आणि सुरुवात फक्त खरखर!" (Google's own figure: over 500 million images, as of 8 Sep 2025; on screen: "Google नुसार, सप्टेंबर २०२५")
3. Contradiction: "AI साडी फोटो बनवतं, पण साडी कधी पाहिलीच नाही!" (careful: the model learned from images; safer: "तुमच्या फोटोवर AI काय करतं, माहीत आहे?")

### F. Revised 16-beat outline (opens with an everyday example; same core idea)

Tag key: [OPEN] = tool whose method is confirmed diffusion/flow; [NOT SAID] = vendor has not said how it works (do not claim diffusion); [LABEL] = provenance fact.

1. **Hook, your phone.** "ChatGPT, Gemini, Instagram वर आपण फोटो बनवतो: साडी लूक, Ghibli, मूर्ती." Show 3 app-style tiles (no logos needed, or generic names). Say nothing about method yet. Number option: "५० कोटी चित्रं" (Google, 8 Sep 2025). [NOT SAID]
2. **The puzzle.** "संगणकाला चित्र काढायला कॅमेरा नाही. मग?" Image = grid of numbers (786,432 for 512x512x3).
3. **Noise = खरखर.** Slider 0-100%.
4. **Forward: ruin a picture in small steps** (DDPM 1000 steps, research model, 2020). Tie: "ही कल्पना ट्रेनिंगमध्ये वापरली जाते".
5. **Training = guess the noise** (loss, part 4 callback).
6. **Reverse: static to picture.** Name Stable Diffusion/FLUX as the examples where this is *confirmed* [OPEN].
7. **Seed = why each result differs.** Tie: "प्रत्येक वेळी वेगळं चित्र का येतं" (everyday: regenerate button).
8. **Prompt steers** (text to numbers, cross-attention). Tie: the prompt box in every app, "साडी, ९० च्या दशकातील लूक".
9. **Guidance dial.** "तुम्ही सांगितलेलं किती ऐकायचं?"
10. **Too slow, so latent** (786,432 vs 16,384, ~48x, SD v1 case). Tie: "म्हणूनच फोन-ॲपला चित्र काही सेकंदात देता येतं" is NOT sourced: avoid; say "म्हणून हे स्वस्त होतं".
11. **Better brain: transformer + flow matching** (DiT, SD3, FLUX, one line). [OPEN]
12. **Fewer steps** (SDXL Turbo 50 to 1, 207 ms, vendor claim). Everyday tie: speed numbers published by apps are only relative (OpenAI: up to 50% lower latency, 8 Sep 2026). [NOT SAID for apps]
13. **Honest map: not every app tells.** One card: "diffusion = मूलभूत कल्पना. ChatGPT: OpenAI म्हणतं GPT-4o 'autoregressive omni model'; Gemini/Midjourney/Firefly: पद्धत जाहीर नाही." This is the safety beat for the claim rule. [NOT SAID]
14. **Your photo, your risk.** Privacy tips from police advisory (attribute; Google said it does not train on user data per press, unresolved); upload fewer faces, check app permissions. Keep neutral.
15. **Labels.** Visible sparkle + invisible SynthID + C2PA (Google, OpenAI vendor statements); ask Gemini "is this made by Google AI?" (Nov 2025). Limit: labels can be removed. India 2026 IT rules (summary-level). [LABEL]
16. **Recap + outro.** Three analogies (noise-cleaner, guide's directions, small sketch). Callback to hook photo. Tease part 14 (owner decides).

(Beats 4+5 and 9+10 can merge if the script needs 15.)

### G. Visual ideas for the new beats

- 1: three phone mockups with generic app-style tiles ("साडी लूक", "३D मूर्ती", "Ghibli"); counter "५० कोटी+" labelled "Google, ८ सप्टेंबर २०२५".
- 7: "Regenerate" button, four different results from one prompt.
- 13: table of apps with traffic-light chips: green "diffusion/flow पुष्टी" (SD, FLUX), grey "कंपनीने सांगितलं नाही" (ChatGPT image step, Gemini, Midjourney, Firefly, Copilot, Apple), with a "GPT-4o = autoregressive omni model (OpenAI, Aug 2024)" note.
- 14: phone gallery with a lock icon; "फोटो अपलोड करण्याआधी तपासा" checklist (permissions, public sharing).
- 15: image with sparkle corner mark, then an invisible-mark X-ray overlay; "Gemini ला विचारा: हे Google AI चं आहे का?".

### H. Pitfalls for this section

- Never say "ChatGPT / Gemini / Midjourney / Firefly / Copilot / Apple Image Playground use diffusion". Only SD, FLUX, SDXL Turbo, Emu (research, 2023) and, at med confidence, Kling are confirmed.
- Do NOT say ChatGPT images are "autoregressive" for the pixel step. OpenAI's quote is for GPT-4o as an omni model (8 Aug 2024). The image page itself does not spell out the image mechanism in its text.
- Do NOT name a "best" tool or cite leaderboard ranks (Canva Craft, MAI-Image-1 claims are vendor/third-party snapshots).
- Do NOT claim Google or OpenAI step counts or seconds; none are published. Do NOT attribute the 207 ms / 1-4 step numbers to any consumer app.
- Do NOT say Gemini or Meta trains on user photos (sources conflict; Jalandhar police said yes, Google press summary said no). Give neutral tips instead.
- Do NOT say "saree trend is in Google's blog": Google's India post does not mention sarees; TechCrunch (17 Sep 2025) does. Attribute correctly.
- Nano Banana 3 is 6 days old at the check date and India availability is not stated; say "नवीन Nano Banana" only if needed, else prefer "Nano Banana (२०२५)". Re-check before upload.
- Sora was announced as discontinued on 24 Mar 2026: do not present it as usable. Midjourney versions/dates are third-party; skip. Grok: do not feature.
- Do NOT claim watermarks make an image safe/real, or that missing labels prove an image is real. Do NOT promise SynthID detection works on every AI image (it covers Google tools only, per Google).
- Marking: attribute vendor numbers ("Google नुसार", "OpenAI नुसार"). Keep Devanagari digits in `ost`.
- India legal summary (labels under 2026 IT rules) remains summary-level; re-open the Gazette text before claiming specifics.

### I. Sources added in this section (all https)

- https://openai.com/index/introducing-4o-image-generation/
- https://openai.com/index/gpt-4o-system-card/
- https://openai.com/index/gpt-4o-image-generation-system-card-addendum/
- https://openai.com/index/introducing-chatgpt-images-2-5/
- https://blog.google/products/gemini/updated-image-editing-model/
- https://blog.google/intl/en-in/company-news/india-goes-bananas-for-google-gemini/
- https://blog.google/technology/ai/nano-banana-pro/
- https://blog.google/innovation-and-ai/technology/ai/nano-banana-2/
- https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
- https://aistudio.google.com/docs/image-generation
- https://blog.google/intl/en-in/company-news/technology/veo-3-launches-in-india/
- https://techcrunch.com/2025/09/17/india-leads-the-way-on-googles-nano-banana-with-a-local-creative-twist
- https://arxiv.org/abs/2309.15807 (Meta Emu)
- https://microsoft.ai/news/introducing-mai-image-1-debuting-in-the-top-10-on-lmarena/
- https://developer.apple.com/videos/play/wwdc2026/375/
- https://www.newsx.com/tech-and-auto/google-gemini-responds-to-safety-concerns-as-banana-saree-trend-goes-viral-know-what-company-said-73470
- Search-only (re-open before use): https://oecd.ai/en/incidents/2025-09-15-5fb8 ; https://www.businesstoday.in/technology/news/story/chatgpt-added-one-million-users-in-last-hour-openai-ceo-sam-altman-tweets-as-ghibli-style-ai-art-goes-viral-470053-2025-04-01 ; https://yourstory.com/2025/04/india-is-now-fastest-growing-market-for-chatgpt-amidst-viral-ghibli-trend- ; https://news.adobe.com/news/2025/10/adobe-max-2025-firefly ; https://www.globenewswire.com/news-release/2026/02/05/3232837/0/en/Kling-AI-Launches-3-0-Model-Ushering-in-an-Era-Where-Everyone-Can-Be-a-Director.html ; https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app
