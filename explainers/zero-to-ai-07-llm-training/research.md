# Research: शून्य ते AI भाग ७ — "LLM कसा train होतो?"

Checked: 2026-12-13. All URLs below were opened in this session (arXiv abstract/HTML pages, Hugging Face model card, Epoch AI pages). Part 6 already covers tokens, embeddings, attention, next-word prediction and a one-line pretraining + RLHF mention; this part goes below that: what the "training loop" physically is, the scale, and the cost.

## 1. Core story (7 beats, ~60 s)

1. **Hook / open loop.** Training = one dumb loop run an unimaginable number of times. Promise: by the end you know what the loop is and why it costs hundreds of crores.
2. **Start: the model is a huge dial-board.** Before training, a model is billions of numbers (weights/parameters) set to random values. Its answers are gibberish. GPT-3 had 175 billion; Llama 3.1 405B has 405 billion; DeepSeek-V3 has 671 billion total.
3. **Step 1: guess, then score the guess (the loss).** Show a sentence with the last word hidden. The model gives probabilities; the "loss" is a single number = how surprised/wrong it was on the real next word. Low loss = good. This is the "marks" number.
4. **Step 2: nudge every dial slightly (gradient descent).** Maths finds, for every weight, which direction makes the loss a little smaller (the "gradient"). Every weight is nudged a tiny step downhill. One step does almost nothing; repeat it trillions of times over trillions of tokens. (Part 5 on learning can be called back: "वजनं सुधार".)
5. **Scale: why it needs a power station.** Numbers: Llama 3.1 405B pretrained on 15.6 trillion tokens, up to 16,000 H100 GPUs, 3.8e25 FLOPs; DeepSeek-V3: 14.8 trillion tokens, 2,048 H800 GPUs, 2.788 million GPU-hours. Epoch: frontier training compute grows ~5x per year.
6. **After pretraining: it can finish text, but not yet help.** Fine-tuning on human-written good answers, then RLHF: humans rank answers, a reward model learns the ranking, the model is nudged toward higher-ranked answers. InstructGPT result: a 1.3B model with this tuning was preferred over raw 175B GPT-3, and the tuning used about 1/60 of GPT-3's pretraining compute (60 vs 3,640 petaflop/s-days). So pretraining = the expensive "reading"; tuning = the cheap "manners".
7. **Why it costs so much + payoff line.** Cost: DeepSeek's own reported official run ≈ US$5.576M (at an assumed $2/GPU-hr, excluding earlier research); Epoch estimates GPT-4's final run ≈ $40M and Gemini Ultra ≈ $30M (amortized hardware + energy); Epoch's median estimate for Grok 4 ≈ $490M. Trend ~2.4x per year. Close: "तुम्ही प्रश्न विचारता तेव्हा हे सगळं झालेलं असतं — फक्त उत्तर काढायला थोडा खर्च." Callback to hook.

(Optional beat to drop if over 60 s: beat 6 detail. Beat order for a 16-year-old: dial-board -> score -> nudge -> scale -> manners -> cost.)

## 2. Facts table

| # | Claim | Exact number / date | Source URL | Confidence |
|---|---|---|---|---|
| 1 | GPT-3 has 175 billion parameters; paper first submitted 28 May 2020 | 175B; 28 May 2020 | https://arxiv.org/abs/2005.14165 | high |
| 2 | GPT-3 models all trained for 300 billion tokens (Table 2.1 caption) | 300B tokens | https://arxiv.org/html/2005.14165 | high |
| 3 | GPT-3's objective is predicting what comes next; training progress reported as cross-entropy validation loss | text of §1, §3.1 | https://arxiv.org/html/2005.14165 | high |
| 4 | Llama 3 flagship: 405B parameters, pretrained on 15.6T text tokens (Meta paper; v1 31 Jul 2024, v3 23 Nov 2024) | 405B; 15.6T | https://arxiv.org/abs/2407.21783 (abstract) and https://arxiv.org/html/2407.21783v3 (tokens) | high |
| 5 | Llama 3 405B trained on up to 16K H100 GPUs (700 W TDP, 80 GB HBM3) | up to 16,000 | https://arxiv.org/html/2407.21783v3 | high |
| 6 | Llama 3 405B pretraining compute 3.8x10^25 FLOPs, "almost 50x more than the largest version of Llama 2" | 3.8e25 FLOPs | https://arxiv.org/html/2407.21783v3 | high |
| 7 | During a 54-day pretraining snapshot, 466 job interruptions (419 unexpected); GPU issues = 58.7% of unexpected issues | 54 days; 466; 419; 58.7% | https://arxiv.org/html/2407.21783v3 | high |
| 8 | Llama 3.1 405B model card: ~15T tokens, 30.84M H100-80GB GPU-hours, knowledge cutoff Dec 2023. NOTE: card says ~15T, paper says 15.6T (same pretraining data, rounded vs exact). Use 15.6T citing the paper, or "लगभग १५ ट्रिलियन" citing the card | 30.84M GPU-hours | https://huggingface.co/meta-llama/Llama-3.1-405B | high |
| 9 | DeepSeek-V3: 671B total parameters (37B active per token), pretrained on 14.8T tokens, full training 2.788M H800 GPU-hours (v1 27 Dec 2024; v2 18 Feb 2025) | 671B; 14.8T; 2.788M | https://arxiv.org/abs/2412.19437 | high |
| 10 | DeepSeek-V3 cluster of 2,048 H800 GPUs; ~180K GPU-hours per trillion tokens = 3.7 days on that cluster | 2,048; 3.7 days/T tokens | https://arxiv.org/html/2412.19437v2 | high |
| 11 | DeepSeek-V3 reported cost: pre-training 2,664K h ($5.328M) + context extension 119K h ($0.238M) + post-training 5K h ($0.01M) = 2,788K h, $5.576M at an assumed $2/GPU-hour; report states this excludes prior research and ablation experiments. Vendor-reported, rental-price assumption | $5.576M | https://arxiv.org/html/2412.19437v2 | high (as vendor claim) |
| 12 | InstructGPT: outputs of 1.3B InstructGPT preferred to 175B GPT-3 (~100x fewer parameters); pipeline = supervised demos, then reward model from human rankings, then RL | 1.3B vs 175B | https://arxiv.org/abs/2203.02155 | high |
| 13 | InstructGPT compute: 175B SFT 4.9 petaflop/s-days, PPO-ptx 60 petaflop/s-days vs GPT-3 pretraining 3,640 | 4.9 / 60 / 3,640 | https://arxiv.org/html/2203.02155 (first 100k chars read) | high |
| 14 | InstructGPT used ~40 contractors (Upwork, ScaleAI); datasets ~13k (SFT), 33k (RM), 31k (PPO) prompts | 40; 13k/33k/31k | https://arxiv.org/html/2203.02155 | high |
| 15 | Epoch AI: amortized hardware + energy cost of frontier training runs grew ~2.4x per year since 2016 (90% CI 2.0-2.9x); cloud-rental approach 2.5x | 2.4x / yr | https://arxiv.org/html/2405.21015v2 | high (2024 estimate) |
| 16 | Epoch AI estimates: GPT-4 final run ~$40M (amortized hardware + energy), hardware acquisition ~$800M; Gemini Ultra ~$30M. Third-party ESTIMATES, not company-disclosed. Final run only | $40M; $30M | https://arxiv.org/html/2405.21015v2 | med (estimate) |
| 17 | Epoch AI (2024 paper): if the trend continues the most expensive publicly announced model costs ~$1 billion by start of 2027 (projection) | ~$1B by 2027 | https://arxiv.org/html/2405.21015v2 | med (projection) |
| 18 | Epoch AI: frontier LLM training compute growing ~5x per year since 2020 (90% CI 4-6x) | 5x / yr | https://epoch.ai/trends/compute (seen via search snippet; page not fetched, so treat as med) | med |
| 19 | Epoch AI: frontier LLM training duration grows ~1.4x/yr; Llama 3.1-405B ~2.93 months, Grok-3 ~2.96 months, Falcon-180B 5.91 months (longest in their table) | 1.4x/yr; ~3 months | https://epoch.ai/data-insights/longest-training-run | high |
| 20 | Epoch AI estimate for Grok 4 (released 9 Jul 2025): ~246 million H100-hours, median cost ~$490M, ~310 GWh electricity; says xAI's public statements are vague so "significant uncertainty". Estimate, not xAI disclosure. Page dated 12 Sep 2025 | 246M H100-h; $490M; 310 GWh | https://epoch.ai/data-insights/grok-4-training-resources | med (estimate) |
| 21 | Epoch model page lists Grok 4 at ~5e26 FLOP, 3.0e12 parameters (search-snippet only; page not fetched; ESTIMATE; do not use on screen) | 5e26 FLOP | https://epoch.ai/models/grok-4 | low-med |

Derived (our arithmetic, label as "सुमारे"): 30.84M GPU-hours / 8,760 h per year ≈ 3,520 GPU-years; 2.788M / 8,760 ≈ 318 GPU-years; 15.6T tokens / 405B params ≈ 38 tokens per parameter. Do not state Llama's total calendar training time or dollar cost (Meta published neither in the sources opened).

Not found / not usable: no 2026 flagship model (GPT-5 class, Gemini 3 class etc.) with an officially published parameter count, token count or GPU-hours was verified. OpenAI/Google do not publish these. The newest sourced numbers are therefore Llama 3.1 (2024), DeepSeek-V3 (Dec 2024) and Epoch's Grok 4 estimate (Sep 2025). Say "२०२४-२५ मधील प्रसिद्ध आकडे" and put "(माहिती डिसेंबर २०२६ पर्यंतची)" in the description.

## 3. Hook angles (Marathi, <= 12 words)

1. Number: "१६,००० जीपीयू, ५४ दिवस — फक्त पुढचा शब्द शिकवायला!" (Llama 3 405B: up to 16K GPUs; 54 days is the *snapshot* window, not total length. Safer variant: "१५ ट्रिलियन शब्दांचे तुकडे वाचून एआय बोलायला शिकतो!")
2. Contradiction: "एआयला कोणी शिकवत नाही, तरी तो शिकतो. कसा?"
3. Direct question: "चॅटजीपीटी शिकताना चुकला, तर त्याला शिक्षा कशी मिळते?"

## 4. Analogies

**A. गुण (marks) + सराव-परीक्षा loop.** Student solves a practice paper -> teacher gives one total score (loss: lower = better, unlike marks) -> student adjusts a million little habits slightly -> next paper. Model = billions of "habits" (weights); loss = "चुकांचा गुण".
Where it breaks: (a) no teacher explains *why*; the maths only tells each weight which way to move, a tiny bit; (b) model never "understands" the answer key, it just reduces average wrongness; (c) the paper is trillions of fill-in-the-blank questions and no question is repeated much; (d) loss is lower-is-better.

**B. डोंगरावरून धुक्यात उतरणं (gradient descent).** Foggy hill, you can only feel the slope under your feet; take a small step downhill, repeat. Valley bottom = low loss. Each of the billions of weights is one direction you can walk in.
Where it breaks: the "hill" has billions of directions, not two; steps are tiny and found by calculation, not feel; you may end in a "good enough" valley, not the lowest one; no one knows the destination.

(Also useful, from the strategy table: GPU = हजारो मदतनीस एकाच वेळी — this is why thousands of GPUs split the same marks-checking job.)

## 5. Visual ideas per beat

1. Hook: counter_stat flipping to १६,००० जीपीयू; or giant tick of "१५.६ ट्रिलियन".
2. Wall of random dials/sliders (zoom out until it is millions), label "वजनं (weights)"; counter 175 B -> 405 B -> 671 B (comparison bars; spec_card for each model, attributed to paper).
3. Sentence "आज हवा खूप ___" with probability bars (गरम 25%, छान 60%...); real answer "थंड" gets 2%; a big red "चूक-गुण (loss)" meter rises.
4. Hilly 3D surface / simple curve with a ball rolling downhill in tiny steps; loss graph falling over steps (the real shape: fast fall, long flat tail); small arrows nudging many sliders.
5. Scale: grid of 16,000 GPU squares filling; timeline bar "२०२० GPT-3: 300 B tokens -> २०२४ Llama 3: 15.6 T tokens" (about 50x more tokens; derived: 15.6T/300B = 52x); calendar showing "३.७ दिवस = १ ट्रिलियन टोकन" (DeepSeek) ; 466 interruptions in 54 days as a small "हार्डवेअर बिघाड" stat (nice wow, shows it is physical).
6. Two-column: कच्चं मॉडेल (completes text rubbishly) vs tuned; humans ranking 2 answers (A better than B) -> reward model -> arrow nudging; bar 3,640 vs 60 showing tuning is tiny (1.3B beats 175B).
7. Cost ladder (counter_stat): $5.6M (DeepSeek-reported, excl. research) -> ~$40M (Epoch est. GPT-4) -> ~$490M (Epoch est. Grok 4); label each "अंदाज"/"कंपनीचा दावा"; line "दरवर्षी ~२.४ पट". Recap: ४ analogies list.

## 6. Pitfalls

- Do NOT say OpenAI/Google/Anthropic published GPT-4/5/Gemini/Claude parameter counts, tokens or costs. They did not (in sources checked). GPT-4 figures are Epoch's estimates only; rumoured "1.8 trillion parameters" style numbers are unsourced: do not use.
- "$5.6 million to train DeepSeek" is a vendor figure for the final run at an assumed $2/GPU-hr rental rate and excludes research, ablations, salaries and the cost of buying the GPUs. Never present it as "total cost to build DeepSeek". Also Epoch's own methods roughly double cost under cloud-rental pricing vs amortization, so cost numbers are not comparable across rows: say "वेगवेगळ्या पद्धतीने मोजलेले".
- Parameters != knowledge; DeepSeek-V3 is mixture-of-experts: 671B total, only 37B active per token. If you show 671B, mention or avoid comparing directly to dense 405B.
- Llama: "up to 16K GPUs" and "54-day snapshot" (a measurement window), not "trained in 54 days". Epoch lists ~2.93 months. Do not say "३ महिने" as Meta's own claim; attribute to Epoch.
- Llama 15.6T (paper) vs ~15T (model card): both real; pick one and cite it.
- "Gradient descent" is not "trial and error": it is calculated direction (backpropagation computes gradient for every weight at once). Do not say the model "tries random changes".
- Loss = the number being minimised; it is not accuracy and not "how many answers wrong". Lower is better.
- RLHF: humans do not retrain the model one answer at a time; ~40 contractors' rankings train a separate reward model which then steers training (InstructGPT). Modern pipelines vary (DPO, AI feedback, verifiable-reward RL): say "RLHF वगैरे पद्धती" and keep to the 2022 description. Part 6 already said the human-score story: add only "reward model" and the 1.3B-beats-175B twist, not a repeat.
- Do not claim training "teaches facts by memorising"; do not claim models "understand". Neutral: "पॅटर्न शिकतं".
- Pretraining compute dominating is true for these cases, but modern 2025-26 reasoning models spend much more on RL post-training; we have no sourced number, so do not claim "tuning is always cheap". Say "InstructGPT च्या वेळी".
- Energy: Llama 405B model card 8,930 t CO2eq location-based (0 market-based); skip unless needed; contested framing.
- Don't reuse Part 6's exact lines ("अब्जावधी वजनं, हजारो जीपीयू, आठवडे ते महिने"); show the numbers instead of repeating.

## 7. Viral Curiosity and Retention Triggers

**Personal stakes (next 12 months):** The AI tools the viewer uses daily (study help, resume writing, coding help, Marathi chatbots) are made by only a few firms because training costs tens to hundreds of millions of dollars; the training numbers decide which tools stay free, which get paid subscriptions, and why smaller/cheaper models (DeepSeek-style) keep appearing. For careers: "fine-tuning" and data work (ranking/correcting answers like InstructGPT's contractors) is real, entry-level AI work. Do not claim specific job or price outcomes; frame as "ह्यामुळे तुमचा फोन/ॲप खर्चिक की स्वस्त ठरतो".

**3 thumbnail / OST triggers (<= 4 words):**
1. "१६,००० जीपीयू!"
2. "१५ ट्रिलियन शब्द!"
3. "चूक-गुण = शिक्षक"

**Mid-video re-hooks:**
- ~25% (after the loss scene): "पण एक गुण सुधारायला किती वेळा हे करावं लागतं? ट्रिलियन वेळा!" (twist: one nudge does almost nothing).
- ~55% (scale scene): "१६,००० जीपीयू चालू असताना, ५४ दिवसांत ४६६ वेळा काहीतरी बिघडलं!" (mystery: how does training survive breakdowns, answered with "saved checkpoints" if time, otherwise leave for the long form).
- ~80% (before cost): "आणि गंमत: ज्याला १.३ अब्ज वजनं आहेत त्याने १७५ अब्जावाल्याला हरवलं. कसं?" -> reveals human feedback; then cost reveal.

**Long-form expansion (8-12 min):** "ChatGPT च्या आत: ट्रेनिंग लूप, स्टेप बाय स्टेप": (1) loss in detail with a tiny 3-word-vocabulary model computed live; (2) backpropagation and gradient descent on a 2-weight toy, then a loss-landscape visual; (3) why GPUs and how thousands are wired (parallelism, checkpoints, the 466 interruptions); (4) data pipeline (filtering, dedup, tokens); (5) scaling laws / Chinchilla (tokens-per-parameter; not sourced here, needs its own research); (6) SFT, RLHF, reward models, DPO; (7) cost breakdown with Epoch method, DeepSeek vs Grok 4; (8) what "open weights" means. Needs additional sources for 5, 6 (modern methods) and any 2026 model.
