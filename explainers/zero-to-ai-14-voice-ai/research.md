# शून्य ते AI भाग १४: "AI आवाज कसा ऐकतं आणि बोलतं?" — research

Date checked: **2026-12-14** (December 2026). Status key: **opened** = page/paper fetched and read this session; **search only** = seen only in search-result snippets (do not state as fact in the script without a re-check). "(derived)" = our own arithmetic from a sourced number.

Series callbacks available: bits (भाग १), neural nets (भाग ५), ChatGPT tokens/attention (भाग ६), LLM training (भाग ७), RAG, agents, quantization, inference engines, diffusion (images from noise).

---

## 1. Core story (16 beats, ~2.5 min)

Simplest correct explanation: **sound is a wiggling air pressure; a phone mic measures it thousands of times a second and stores numbers (bits). To "hear", AI turns those numbers into a picture of sound (spectrogram) and reads it like a transformer reads tokens. To "speak", it runs the same thing backwards: text → picture of sound → numbers → speaker. Live assistants glue ear + brain + mouth together, and newer ones fuse all three into one model.**

1. **Hook (meta):** "हा आवाज माणसाचा नाही!" This narration is an AI voice (Google Chirp 3 HD). Reveal later that the channel itself uses it.
2. **Where you already meet it:** Gboard mic typing, YouTube auto-captions, WhatsApp voice-message transcript, Gemini Live in Marathi, ChatGPT voice, Meta AI voice. All are the same two tricks: ear (STT) and mouth (TTS).
3. **Sound = air pressure wave.** Speaker's vocal cords push air; mic membrane moves; a wiggly line.
4. **Sampling → numbers.** Mic measures the wiggle 16,000 times per second (16 kHz, what Whisper uses). Each measurement = a number = bits (callback भाग १). 1 sec = 16,000 numbers; 30 sec = 480,000 numbers (derived).
5. **Numbers are too raw → spectrogram.** Split into tiny slices (25 ms, every 10 ms), measure how much energy at each pitch band. Stack slices = a picture: time across, pitch up, brightness = loudness. Mel = bands spaced the way ears hear pitch. So sound becomes an *image* (callback to images/diffusion and neural nets "seeing" pixels).
6. **STT (ear): Whisper.** 30-second chunk of log-Mel picture → encoder-decoder transformer (callback भाग ६ attention) → writes text tokens one by one (callback tokens). Trained on 680,000 hours of audio+transcript pairs (callback भाग ७ training: examples, not rules).
7. **Indian-language ear is harder.** Less data for Marathi, many dialects, code-mixing, noise. Whisper large-v2 Marathi FLEURS WER 38.3% vs ~Hindi much lower; AI4Bharat built IndicWhisper/IndicVoices from Indian recordings to fix it. (WER = % of words wrong.)
8. **Mouth (TTS) step 1: text → what to say.** Numbers, English words, abbreviations ("₹५०० चे UPI") must be turned into pronounceable words; then into sounds (phonemes) and a *predicted spectrogram* (Tacotron 2 idea: text in, mel picture out).
9. **Mouth step 2: spectrogram → real sound.** A vocoder (WaveNet in 2016–17) paints the 16,000+ numbers per second that a speaker plays. Tacotron 2 scored MOS 4.53 vs 4.58 for human recordings (paper's own test, English).
10. **Modern trick: audio tokens.** Compress sound into a few "audio token" chips (neural codec), then a language model predicts audio tokens just like words (VALL-E idea: 3-sec sample can clone a voice). Same next-token game as ChatGPT (callback भाग ६/७).
11. **Why Marathi TTS is hard:** less clean studio data, intonation/stress, mixed Marathi+English+digits, and the model must not sound like a news robot. Google Chirp 3 HD, Sarvam Bulbul list Marathi; quality still varies.
12. **Live assistant, old pipeline:** mic → STT → LLM (brain) → TTS → speaker. Three models in a row = delays add up. OpenAI says old Voice Mode averaged 2.8 s (GPT-3.5) / 5.4 s (GPT-4).
13. **Live assistant, new native-audio models:** one model takes audio in and puts audio out; OpenAI says GPT-4o responds in as little as 232 ms, average 320 ms (vendor claim, 2024), roughly human turn-taking. Tone, interruptions, laughter survive because audio is not squashed to text first. Google says Gemini 2.5 Flash Native Audio now rolling into Gemini Live (no official latency figure found).
14. **Where it fails:** accents/dialects, noise, two people talking, languages mixing; auto-captions "might misrepresent" speech (YouTube's own words). Always check important captions.
15. **Safety: voice cloning scams.** 3 seconds of voice can be enough for research systems (VALL-E paper). Police advisories (Tamil Nadu, Uttarakhand): "relative in trouble" calls. Rule: hang up, call back on the saved number, family code word.
16. **Recap + meta twist + CTA:** ear = picture of sound read by transformer; mouth = text → picture → sound; live = all fused. "तुम्ही इतका वेळ AI चा आवाज ऐकत होता" (Chirp 3 HD). Next part teaser.

---

## 2. Facts table

| # | Claim | Exact number / date | Source URL | Status | Confidence |
|---|---|---|---|---|---|
| 1 | Whisper trained on multilingual + multitask supervised data | 680,000 hours | https://arxiv.org/abs/2212.04356 | opened | high |
| 2 | Same, from OpenAI's release post (2nd independent source: vendor blog vs paper) | 680,000 hours; posted 21 Sep 2022; ~1/3 audio non-English; 30-s segments → log-Mel → encoder-decoder transformer | https://openai.com/index/whisper/ | opened | high |
| 3 | Whisper audio resampled | 16,000 Hz | https://ar5iv.labs.arxiv.org/html/2212.04356 (paper full text) | opened | high |
| 4 | Whisper input features | 80-channel log-magnitude Mel spectrogram; 25 ms windows, 10 ms stride | https://ar5iv.labs.arxiv.org/html/2212.04356 | opened | high |
| 5 | Whisper chunking | "break audio files into 30-second segments" | https://ar5iv.labs.arxiv.org/html/2212.04356 | opened | high |
| 6 | Whisper architecture | "encoder-decoder Transformer" | same | opened | high |
| 7 | Non-English share | 117,000 hours cover 96 other languages; 125,000 h X→English translation data; 99 language targets total (sec 2.1) | same | opened | high |
| 8 | Whisper large-v2 Marathi FLEURS WER | 38.3% (Table 13) | same (appendix; read via page summariser, re-check table before showing on screen) | opened | med |
| 9 | Marathi training hours inside Whisper | NOT verified (figure only, not in text). Do not state. | same | opened, absent | n/a |
| 10 | Samples per second / audio size | 16,000/s; 30 s = 480,000 numbers | (derived from #3, #5) | derived | high |
| 11 | Sampling needs >= 2x signal bandwidth (Nyquist-Shannon) | rate must be at least twice bandwidth | https://en.wikipedia.org/wiki/Nyquist%E2%80%93Shannon_sampling_theorem | opened | high |
| 12 | Mel scale = pitch scale of equal perceived steps; 1000 Hz = 1000 mel; Stevens-Volkmann-Newman 1937; m = 2595 log10(1+f/700) | as stated | https://en.wikipedia.org/wiki/Mel_scale | opened | high |
| 13 | Tacotron 2: char embeddings → mel spectrogram (seq2seq) → modified WaveNet vocoder; MOS 4.53 vs 4.58 professionally recorded; submitted 16 Dec 2017, ICASSP 2018 | as stated (English) | https://arxiv.org/abs/1712.05884 | opened | high |
| 14 | WaveNet: deep neural net generating raw audio waveforms; submitted 12 Sep 2016 | as stated | https://arxiv.org/abs/1609.03499 | opened | high |
| 15 | VALL-E: TTS as language modelling over neural-codec discrete codes; 60K hours English; 3-second enrolled recording; 5 Jan 2023 | as stated | https://arxiv.org/abs/2301.02111 | opened | high |
| 16 | GPT-4o voice latency: as little as 232 ms, average 320 ms; older Voice Mode averages 2.8 s (GPT-3.5), 5.4 s (GPT-4); old = three separate models; GPT-4o = one model end-to-end across text, vision, audio; announced 13 May 2024 | vendor claim | https://openai.com/index/hello-gpt-4o/ | opened | high (as vendor claim) |
| 17 | Same latency + end-to-end statement; preset voices only; output classifier blocks off-voice audio; unauthorised voice generation named as impersonation risk | vendor | https://openai.com/index/gpt-4o-system-card/ | opened | high (as vendor claim) |
| 18 | ChatGPT Voice now defaults to "GPT-Live"; Live listens and speaks at the same time (interruptible); Standard/Advanced voice choice removed "as of December 11, 2026"; Hindi voices listed, Marathi not mentioned; voice audio/video clips stored with transcript 30 days | checked 2026-12-14 | https://help.openai.com/en/articles/8400625-voice-mode-faq | opened (via summariser; re-open before quoting model names) | med |
| 19 | Gemini Live Hindi launch 3 Oct 2024; Marathi + 7 others "in the coming weeks"; AI Overviews also planned for Marathi | 3 Oct 2024 | https://blog.google/intl/en-in/company-news/outreach-initiatives/google-for-india-2024-bringing-ai-to-every-indian-across-our-products/ | opened | high |
| 20 | Gemini app in India supports English + 9 Indian languages incl. Marathi | per Google India blog | https://blog.google/intl/en-in/company-news/technology/gemini-in-india-now-on-mobile-multilingual-and-more-powerful-for-your-everyday-tasks/ | search only | med |
| 21 | Gemini 2.5 Flash Native Audio updated; GA on Vertex AI, preview in Gemini API; rolling out in Gemini Live and Search Live; no latency figure in post; Live speech translation 70+ languages, 2000 pairs, beta in Translate app incl. India; page undated (model ID 12-2025) | ~Dec 2025 | https://blog.google/products/gemini/gemini-audio-model-updates/ | opened | high (content) / med (date) |
| 22 | Vertex AI lists GA native-audio release 12 Dec 2025 | 12 Dec 2025 | https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/2-5-flash-live-api | search only | med |
| 23 | Search Live in India: English + Hindi (Oct 2025) | Oct 2025 | https://techcrunch.com/2025/10/08/googles-search-live-comes-to-india-ai-mode-gets-more-languages | search only | med |
| 24 | WhatsApp voice-message transcripts announced 21 Nov 2024; "generated on your device so that no one else, not even WhatsApp, can hear or read"; launch in limited languages, more later. Marathi support NOT confirmed | 21 Nov 2024 | https://blog.whatsapp.com/introducing-voice-message-transcripts | opened | high (announcement) / Marathi unknown |
| 25 | Meta AI in India voice (Muse Spark): English, Hindi, Bengali; code-switch mid-chat; voice via standalone Meta AI app first; no Marathi found. No official Meta page opened | 2026 (date unconfirmed) | https://www.newsbytesapp.com/news/science/meta-launches-muse-spark-voice-ai-conversation-feature-in-india/tldr | search only | low-med |
| 26 | Meta AI available to all in India (text) June 2024 | Jun 2024 | https://about.fb.com/news/2024/06/meta-ai-arrives-in-india-leading-ai-assistant-now-at-your-fingertip/ | search only | med |
| 27 | Gboard/Google app voice input added Marathi (among 8 Indian languages), Aug 2017 | Aug 2017 | https://india.googleblog.com/2017/08/type-less-talk-more-in-eight-indian.html | search only (snippet) | med |
| 28 | YouTube automatic captions: Marathi is in the supported list; machine-generated; quality varies; accents, dialects, noise can cause errors | checked 2026-12-14 | https://support.google.com/youtube/answer/6373554?hl=en | opened | high |
| 29 | Vistaar / IndicWhisper: 59 benchmarks, 12 Indian languages, 10.7K h training data, IndicWhisper lowest WER on 39/59, avg 4.1 WER lower; INTERSPEECH 2023; submitted 24 May 2023 | as stated | https://arxiv.org/abs/2305.15386 | opened | high |
| 30 | IndicWhisper beat Google STT on 57/59 benchmarks; Hindi: Google 23.9 WER, Azure 20 | secondary snippet of paper | https://ar5iv.labs.arxiv.org/html/2305.15386 | search only | med |
| 31 | IndicVoices: ~7,348 h natural speech, 16,237 speakers, 22 languages, 145 districts, ~1,639 h transcribed, 74% extempore / 17% conversational / 9% read | as stated | https://arxiv.org/abs/2403.01926 | opened | high |
| 32 | AI4Bharat ASR page: all 22 scheduled languages, 400+ districts, 300,000 h raw speech, 6,000 h transcribed (differs from IndicVoices paper numbers: later project stage; record both, prefer paper) | as stated | https://ai4bharat.iitm.ac.in/areas/asr/ | opened | med |
| 33 | Bhashini: govt DPG for Indian-language AI; Parliament reply: 350+ AI models, services ASR/MT/TTS/OCR; one govt slide: voice covers 13 languages vs 22 for text. Official counts conflict; no usable per-language page opened (bhashini.gov.in homepage returned no data, PIB page returned 403) | – | https://pib.gov.in/PressReleasePage.aspx?PRID=2239132 | search only | low-med |
| 34 | Sarvam docs: STT Saaras v4 (23 languages = 22 Indian + English, incl. mr-IN); TTS Bulbul v4 Flash (10 languages, 200+ voices) and Bulbul v3 (11 languages, 30+ speakers); Marathi in all | docs checked 2026-12-14 | https://docs.sarvam.ai/api-reference-docs/getting-started/models.md | opened | high (vendor docs) |
| 35 | Google Cloud TTS Chirp 3: HD: supports mr-IN and hi-IN; 30 voices; streaming synthesis | checked 2026-12-14 | https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd | opened | high |
| 36 | Tamil Nadu Police advisory on AI voice-cloning impersonation; reported 29 Apr 2024; advice: beware urgent money requests, verify via secure channel / video call | 29 Apr 2024 | https://inc42.com/?p=454767 | opened | high |
| 37 | Uttarakhand Cyber Cell / FCRF advisory: emergency voice messages asking for money; call person back on verified number | date unconfirmed | https://the420.in/uttarakhand-cyber-cell-ai-voice-cloning-fraud-advisory/ | search only | med |
| 38 | Scale: 28.15 lakh cyber-fraud complaints, Rs 22,495 crore losses in 2025; no separate national figure for AI voice-cloning fraud | single report | (Pioneer, via search) https://dailypioneer.com/news/when-your-voice-is-no-longer-proof | search only | low – do not use |
| 39 | Alexa Hindi/Indian-language voice | not researched | – | not found | – |
| 40 | No RBI/PIB voice-cloning advisory found in search | – | – | not found | – |

Usage numbers: no vendor-official India voice usage figure was opened. Reported "India is Meta AI's largest user market" (WhatsApp's Will Cathcart, via newsbytes) is search only; do not use.

---

## 3. Hook angles (Marathi, ≤12 words)

1. **Meta / contradiction:** "हा आवाज माणसाचा नाही!" (4 words) (our channel's voice is Chirp 3 HD).
2. **Surprising number:** "०.३२ सेकंदात AI तुमच्याशी बोलतं!" (OpenAI's 320 ms average, vendor claim, say "कंपनीच्या मते").
3. **Direct question:** "कान नसलेलं AI तुमचं मराठी ऐकतं कसं?"

---

## 4. Visual ideas per beat (canvas, cartoon)

1. Hook: big waveform with "AI?" stamp, caption reveal "हा आवाज माणसाचा नाही!" and a tiny label "Chirp 3 HD" at the end.
2. Phone mock with 6 app icons (Gboard mic, YouTube CC, WhatsApp, Gemini, ChatGPT, Meta AI) popping in with a mic and a speaker symbol each.
3. Animated wavy line from a speaker/mouth to a mic membrane; "हवेचा दाब" label.
4. Waveform with dots on it; counter 16,000 per second ticking; dots become a column of digits/bits (callback भाग १ bits); "३० सेकंद = ४,८०,००० संख्या".
5. Waveform slices into 25 ms strips → each strip becomes a column of coloured bars → columns stack into a heat-map picture (spectrogram); label "मेल (Mel) = कानाला जसं ऐकू येतं तसे पट्टे"; pixel-grid echo of the earlier "image = numbers" idea.
6. 30-s picture drops into a "कान" box (encoder) then token chips of Marathi words pop out one by one; "६,८०,००० तास" counter with a stack of audio+text pairs.
7. Bar chart: Whisper large-v2 Marathi WER 38.3% vs English small value (only use if both read from the table); badge "AI4Bharat: IndicVoices ७,३४८ तास, २२ भाषा, १४५ जिल्हे"; map of India with district dots.
8. Text "₹५०० चे UPI payment" cleaned into spoken words, then into phoneme chips.
9. Predicted spectrogram picture → paintbrush "vocoder" → waveform → speaker icon; MOS bar 4.53 vs 4.58 labelled "माणूस vs मशीन (इंग्रजी, २०१७)".
10. Waveform → compress into 8 coloured audio-token chips → language-model arrow predicting the next chip (like भाग ६ word chips); "३ सेकंदाचा नमुना" tag.
11. Split screen: Marathi vs English data pile (do not put numbers unless sourced; use qualitative size), mixed-language sentence with colour-coded Marathi/English/digits.
12. Pipeline arrows: mic → [STT] → [LLM] → [TTS] → speaker, with stopwatch bars 2.8 s and 5.4 s adding up.
13. Single big box "audio in → audio out" with a 0.32 s stopwatch; person icon beside it showing "संभाषणात माणूसही असाच क्षणात उत्तर देतो" (do NOT state a human-gap number: Stivers source not opened).
14. Noisy waveform with a crowd; caption with deliberately wrong words highlighted red; YouTube quote "चुका होऊ शकतात".
15. Phone ringing "आई, मला मदत हवी" with a scammer silhouette; checklist: थांबा, परत फोन करा, कोड-वर्ड.
16. Recap list with 3 icons (picture / brush / fused box) and the opening waveform returns with "AI voice" tag.

---

## 5. Pitfalls

- **Latency:** 232/320 ms is OpenAI's own claim for GPT-4o in May 2024. Never present as independent measurement or as the figure for Gemini/Meta/Marathi. No official Google latency figure found; forum posts of 3-7 s are anecdotes, do not cite.
- **Marathi support is uneven by product.** Confirmed: YouTube captions (Marathi listed), Sarvam STT/TTS, Chirp 3 HD, Gemini announced Marathi (Oct 2024, "coming weeks"; rollout not independently confirmed). NOT confirmed: Marathi in WhatsApp transcripts, ChatGPT Live voice list (Hindi named, Marathi not), Meta AI voice (English/Hindi/Bengali). Say "मराठीत चालतं" only for confirmed ones.
- **Do not claim** Whisper has X hours of Marathi (not verified). The 38.3% Marathi WER is on FLEURS read speech; real calls are worse (IndicWhisper trained on clean data also drops on spontaneous speech, per a Hugging Face post, secondary). Don't say "AI ला मराठी येत नाही".
- WER ≠ "accuracy %". Explain as "१०० शब्दांत ३८ चुकतात" only if the 38.3% is re-verified.
- IndicVoices numbers differ between the paper (7,348 h, 145 districts) and AI4Bharat page (300,000 h raw, 400+ districts): different scopes; use the paper numbers, label the source.
- Bhashini counts (13 vs 22 vs 22+ languages) conflict; avoid a hard number or say "सरकारी भाषिणी प्रकल्प" without counts.
- Tacotron 2 MOS 4.53 is English, 2017, the authors' own test; "as good as human" is an overstatement.
- WaveNet/Tacotron are history; today's production TTS (Chirp 3 HD, Bulbul) architectures are not public in detail; say "आधुनिक TTS ... अशाच कल्पना वापरतात", not "Chirp 3 uses VALL-E".
- VALL-E: research paper, English only, authors' claim; "3 seconds is enough to clone" is the paper's lab result, not a guarantee for all tools. Not released as a public product.
- A spectrogram is "an image" as a representation; Whisper's front end is log-Mel features fed to a transformer encoder, not a picture file. Keep metaphor, avoid "Whisper uses a CNN for images".
- "Tokens": Whisper outputs *text* tokens; "audio tokens" (codec) belong to the TTS/native-audio side. Do not conflate; do not claim GPT-4o or Gemini internal design beyond vendor statements ("single model end-to-end").
- Voice cloning scams: use only police advisories (Tamil Nadu, Uttarakhand). No RBI/PIB advisory found. Do not quote rupee loss totals (single secondary source).
- On-device claim applies to WhatsApp transcripts per WhatsApp's own blog; do not extend to other apps.
- Our own channel: say it is an AI voice (Google Chirp 3 HD, per project docs); also tick YouTube "altered/synthetic content" disclosure. Do not claim a specific Chirp "human actor" or training data.
- ChatGPT help page changes fast (GPT-Live naming, 11 Dec 2026 change). Use generic "ChatGPT चा व्हॉइस मोड" and add "(माहिती डिसेंबर २०२६ पर्यंतची)".
- Devanagari digits in OST headlines (Kalam fonts make Latin 5 look odd).

---

## 6. Viral Curiosity & Retention Triggers

**Personal stakes (next 12 months):** Voice is becoming the default way to use a phone in Marathi: dictate WhatsApp messages instead of typing, read voice-note transcripts in a meeting, ask Gemini in Marathi, and call-centre/bank bots will answer in Indian languages. The same tech lets scammers fake a relative's voice from a short clip on Instagram or a reel: the viewer's parents and wallet are the target. A 5-second family code-word habit protects them.

**3 Thumbnail / OST triggers (≤4 words):**
1. "हा आवाज AI आहे!"
2. "३ सेकंद = तुमचा आवाज!" (VALL-E lab claim, say "संशोधनात")
3. "०.३२ सेकंद! AI बोलतं"

**3 Mid-video re-hooks:**
- ~25% (beat 4-5): "आवाजाचा फोटो काढला तर? AI ला तोच दिसतो - पुढे पाहा तो फोटो."
- ~55% (beat 9-10): "AI फक्त शब्दच नाही - आवाजाचेही टोकन्स बनवतं! ३ सेकंदात तुमचा आवाज कॉपी होऊ शकतो?"
- ~80% (beat 14-15): "आणि आता सर्वात धोकादायक भाग: कोणीतरी तुमच्या आईला तुमच्या आवाजात फोन केला तर?" then the reveal that this video's voice is AI.

**Long-form expansion (8-12 min):** "Whisper आतून: ऑडिओ → स्पेक्ट्रोग्राम → शब्द" with a live demo transcribing Marathi, Hindi, English side by side and showing where it errs (dialects: Varhadi/Konkani/Ahirani), plus "Marathi voice AI कशी बनते": data collection (IndicVoices-style), fine-tuning, TTS training, running locally (callback quantization + inference engines), and "Voice cloning: कसं ओळखायचं" with a safety checklist.
