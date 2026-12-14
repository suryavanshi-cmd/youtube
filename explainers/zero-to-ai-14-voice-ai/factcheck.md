# Fact-check: zero-to-ai-14-voice-ai

Checked 2026-12-14 against the brief's sources plus independent pages (arXiv abstracts, Google/OpenAI/YouTube primary pages, DT Next).
I also compared `voiceover` and `spoken_voiceover` for every scene. All numbers match: 16,000 / 4,80,000 / 25 / 6,80,000 / 22 / 7,000 / ₹500 / 2017 / 4.53 / 4.58 / 2023 / 3 / 2.8 / 5.4 / मे 2024 / 320 / 14.

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook, Outro | "हा आवाज माणसाचा नाही!" (the narration is synthetic) | ✅ | The brief's voice is `google / mr-IN-Chirp3-HD-Charon`. This is a true reveal, not an exaggeration. | — |
| 2 | MetaReveal | The channel's voice is Google Chirp 3 HD, and Chirp 3 HD supports Marathi (mr-IN) | ✅ | https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd lists "Marathi (India) mr-IN". It is not marked Preview. | — |
| 3 | MetaReveal (param) | "आवाज: ३०" | ✅ | The same page lists 30 voice names (Achernar … Zubenelgenubi). Note: the page gives one shared list and no per-locale count. It is fine as "30 voices". | — |
| 4 | Everyday | YouTube makes Marathi auto-captions | ✅ | https://support.google.com/youtube/answer/6373554 lists Marathi among the automatic-caption languages. | — |
| 5 | Everyday | WhatsApp voice-message transcripts exist | ✅ | https://blog.whatsapp.com/introducing-voice-message-transcripts. The script makes no claim about Marathi support, which keeps it safe. | — |
| 6 | Everyday | Gemini Live in Hindi | ✅ | https://blog.google/intl/en-in/company-news/outreach-initiatives/google-for-india-2024-bringing-ai-to-every-indian-across-our-products/ (3 Oct 2024): Hindi first, then 8 more languages including Marathi. | Optional, stronger angle: "Gemini Live हिंदी-मराठीत" (Marathi is in the list too). |
| 7 | Everyday | ChatGPT voice mode, keyboard mic typing | ✅ | https://help.openai.com/en/articles/8400625-voice-mode-faq; this is common knowledge. | — |
| 8 | SoundWave | Sound is vibration in the air, and the mic diaphragm turns it into a waveform | ✅ | This is basic physics. "माइकचा पातळ पडदा" is a good Marathi rendering of diaphragm. | — |
| 9 | Sampling | Whisper uses 16,000 samples per second, and 30 s = 4,80,000 numbers | ✅ | Whisper paper: "All audio is re-sampled to 16,000 Hz" https://arxiv.org/abs/2212.04356. The maths holds: 16,000 × 30 = 4,80,000. | — |
| 10 | Spectrogram | 25 ms windows; "८० Mel पट्टे × ३,००० तुकडे"; 30 s = one image | ✅ | Whisper paper: "80-channel log-magnitude Mel spectrogram … 25-millisecond windows with a stride of 10 milliseconds", 30-second segments, so 30 s / 10 ms = 3,000 frames. https://ar5iv.labs.arxiv.org/html/2212.04356. Note: the later Whisper large-v3 uses 128 Mel bins. 80 is correct for the original paper. | — |
| 11 | WhisperEar | Whisper is a transformer that writes token by token and was trained on 6,80,000 hours of audio–text pairs | ✅ | The paper says "680,000 hours of labeled audio" and describes an encoder-decoder transformer. https://openai.com/index/whisper/ | — |
| 12 | MarathiEar | YouTube itself says auto-captions can be wrong | ✅ | The YouTube help page says auto captions "might misrepresent the spoken content due to mispronunciations, accents, dialects, or background noise". | — |
| 13 | MarathiEar | IndicVoices (AI4Bharat, 2024): 22 languages, 145 districts, 7,348 hours (VO: "7,000 हून जास्त तास") | ✅ | arXiv abstract, https://arxiv.org/abs/2403.01926 (4 Mar 2024): 7,348 hours, 16,237 speakers, 145 districts, 22 languages. Caveat: only 1,639 of those hours are transcribed. The VO says "तास", not "लिखाण-जोड्या", so it is still accurate. | — |
| 14 | TextToSay | TTS first rewrites "₹500 चं UPI" as speakable words (text normalisation), then turns them into sounds, then into a spectrogram | ✅ | Standard TTS front-end, as in Tacotron 2 https://arxiv.org/abs/1712.05884 | — |
| 15 | Vocoder | Tacotron 2 (2017), English listening test: 4.53 vs 4.58 for real recordings, out of 5 | ✅ | Abstract: "MOS of 4.53 comparable to a MOS of 4.58 for professionally recorded speech". Submitted 16 Dec 2017. These scores are for the whole system (spectrogram model + WaveNet vocoder). The VO says "Tacotron 2 च्या चाचणीत", which is fine. | — |
| 16 | AudioTokens | VALL-E (2023) produces the same voice from a 3-second sample | ✅ | https://arxiv.org/abs/2301.02111 (5 Jan 2023): "only a 3-second enrolled recording of an unseen speaker". This was a research model and was not released. The VO says "संशोधनात", which is correct. | — |
| 17 | MarathiVoices | Google Chirp 3 HD and Sarvam Bulbul both list Marathi | ✅ | Chirp 3 HD docs (mr-IN). Sarvam docs https://docs.sarvam.ai/api-reference-docs/getting-started/models.md: the Bulbul language list includes Marathi. | — |
| 18 | OldPipeline | The old voice mode chained 3 models (STT → LLM → TTS) and took 2.8–5.4 s on average, according to OpenAI | ✅ | https://openai.com/index/hello-gpt-4o/: "pipeline of three separate models", "latencies of 2.8 seconds (GPT-3.5) and 5.4 seconds (GPT-4) on average". | — |
| 19 | NativeAudio | One model takes audio in and gives audio out, with a 320 ms average (OpenAI claim, May 2024) | ✅ | The same page says "as little as 232 milliseconds, with an average of 320 milliseconds". The claim is attributed to the vendor and dated correctly. | — |
| 20 | NativeAudio | "Google नुसार, Gemini Live मध्येही native-audio मॉडेल **येतंय**" | ⚠️ outdated tense | https://blog.google/products/gemini/gemini-audio-model-updates/ says Gemini 2.5 Flash Native Audio "has also started rolling out in Gemini Live and Search Live". That post is about a year older than today (Dec 2026). "येतंय" (is coming) makes old news sound like it is still on the way. | VO: "Google नुसार, Gemini Live मध्येही native-audio मॉडेल आणायला सुरुवात झाली आहे." / spoken: "गूगलनुसार, जेमिनी लाइव्हमध्येही नेटिव्ह ऑडिओ मॉडेल आणायला सुरुवात झाली आहे." |
| 21 | CloneScam | Tamil Nadu Police advice: don't rush and call back on a number you know | ✅ | DT Next (Apr 2024), quoting ADGP Sanjay Kumar: "Be wary of unexpected requests for money, especially if they involve urgent situations…", "contact the supposed caller through a known, verified number". https://www.dtnext.in/news/city/scamsters-using-ai-technology-to-clone-voices-and-deceive-public-warns-tamil-nadu-police-781810. Also see https://inc42.com/?p=454767. | — |
| 22 | CloneScam | "घरात एक कोड-वर्ड ठेवा!" said right after "तमिळनाडू पोलिसांचा सल्ला:", so it sounds like police advice | ⚠️ misattribution risk | Neither Inc42 nor DT Next's report of the TN Police advisory mentions a code word. The code word is sound general advice, but it is not from this source. | VO: "तमिळनाडू पोलिसांचा सल्ला: घाई नको, ओळखीच्या नंबरवर परत फोन करा. आणि आपला उपाय — घरात एक कोड-वर्ड ठेवा!" / spoken: same text with "आणि आपला उपाय — घरात एक कोड-वर्ड ठेवा!" Also add the 1930 cyber helpline from the same advisory to the description if wanted. |
| 23 | Description | Source list and "(माहिती डिसेंबर २०२६ पर्यंतची)" | ✅ | All numbers above trace to primary sources. The Mel-scale Wikipedia link is the only Wikipedia source, and the Whisper paper backs the same claim. | — |

## Notes (no change required)
- Marathi technical terms: "आवाजाचं चित्र (spectrogram)", "माइकचा पडदा", "वादक स्वरलिपीतून गाणं वाजवतो" (vocoder analogy) and "ध्वनी" (phoneme or sound-unit) are all acceptable for a lay audience.
- The `tokens_attention` probabilities (0.62, 0.21, 0.68, 0.14) are made-up example values. They present no factual claim.

## Summary
0 ❌, 2 ⚠️ (#20 Gemini Live tense, #22 code-word attribution), 21 ✅.

**Verdict: PASS** (no ❌, ≤2 ⚠️). Applying the two rewordings above is recommended before the final render.
