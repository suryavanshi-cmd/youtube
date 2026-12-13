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
