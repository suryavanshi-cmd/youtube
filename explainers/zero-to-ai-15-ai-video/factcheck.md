# Fact-check: zero-to-ai-15-ai-video (शून्य ते AI भाग १५: AI Video)

Checked: 2026-12-14. Scope: `voiceover`, `spoken_voiceover`, `ost`, visual `params`, title/description.
Each claim was checked against the brief's sources plus at least one independent source.

## Claims

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook | "हा व्हिडिओ कोणीच शूट केलेला नाही!" / ost "कॅमेरा: शून्य!" | ✅ | True as a framing (AI clips have no camera; this explainer is itself rendered, not shot) | — |
| 2 | Hook params.sub | "कॅमेरा नाही, माणूस नाही" | ⚠️ | An AI video always has a person writing the prompt, and this channel's video is made by a person too. "No human" goes too far for the hook. | `"sub": "कॅमेरा नाही, शूटिंग नाही"` |
| 3 | Everyday | AI videos are common in Instagram reels / WhatsApp forwards | ✅ (no number given) | https://about.fb.com/news/2025/09/introducing-vibes-ai-videos/ (Vibes can cross-post to Instagram/Facebook) | — |
| 4 | FlipBook | Video = many still pictures shown fast | ✅ | General fact (frame rate). No number on screen, so no source needed | — |
| 5 | Part13Callback | Image diffusion: start from noise and remove it step by step | ✅ | https://arxiv.org/abs/2204.03458 (the method extends image diffusion) | — |
| 6 | Flicker | Making each frame on its own gives inconsistent, flickering frames | ✅ | Abstract of https://arxiv.org/abs/2204.03458 ("temporally coherent" is the goal); OpenAI Sora report says giving the model "foresight of many frames at a time" keeps a subject the same: https://openai.com/index/video-generation-models-as-world-simulators/ | — |
| 7 | AllTogether | All frames are noised and cleaned together, so neighbouring frames match | ✅ (simplified) | Same two sources. Ho et al. 2022 use a joint space-time (3D U-Net) denoiser. Sora uses spacetime patches over the whole clip. | — |
| 8 | Prompt (voiceover) | The text prompt steers the denoising | ✅ | Sora report: "text-conditional diffusion models" (link above) | — |
| 9 | Prompt (params.next) | On screen: "NEXT TOKEN →" with bars "लाटा 60%", "वाळू 30%" (the `tokens_attention` template draws these) | ⚠️ | The percentages are made up, and next-token prediction is how ChatGPT-style LLMs work, not how a diffusion video model uses a prompt. A factual video showing it misleads viewers, and nobody would check the numbers. | Remove the bars: `"next": []` (the template skips them when empty). Keep `tokens` and `focus`. |
| 10 | HowLearned | Learned from many videos plus their text descriptions | ✅ | Sora report: trained on videos with captions (re-captioning technique), link above | — |
| 11 | PatternNotPhysics | "AI ला भौतिकशास्त्र कळत नाही. त्याला फक्त पॅटर्न माहीत. OpenAI नेच कबूल केलं." | ⚠️ | OpenAI admitted only that Sora "does not accurately model the physics of many basic interactions, like glass shattering" (15 Feb 2024, link above). OpenAI never said its AI "knows only patterns". The same report calls these models "world simulators". Putting "OpenAI नेच कबूल केलं" right after the "only patterns" claim credits OpenAI with something it did not say. | voiceover: `पण ट्विस्ट! AI ला भौतिकशास्त्राचे नियम कोणी शिकवलेले नाहीत. ते पॅटर्नवरून अंदाज लावतं. OpenAI नेच लिहिलं — त्यांच्या Sora ला काच फुटणं नीट जमायचं नाही! मग व्हिडिओ इतके छोटे का?` spoken: `पण ट्विस्ट! एआयला भौतिकशास्त्राचे नियम कोणी शिकवलेले नाहीत. ते पॅटर्नवरून अंदाज लावतं. ओपन एआयनेच लिहिलं — त्यांच्या सोराला काच फुटणं नीट जमायचं नाही! मग व्हिडिओ इतके छोटे का?` |
| 12 | PatternNotPhysics | Sora could not get glass shattering right | ✅ | https://openai.com/index/video-generation-models-as-world-simulators/ (the past tense "जमायचं" is right because Sora is shut down) | — |
| 13 | ShortClips | "Google नुसार, Veo चे व्हिडिओ — 8 सेकंदांचे" / bar Veo = 8 | ✅ | https://deepmind.google/models/veo/ ("Veo videos are 8 seconds long", Veo 3.1 current); https://blog.google/intl/en-in/company-news/technology/veo-3-launches-in-india/ (8-second videos) | — |
| 14 | ShortClips | "Kling चं **नवं** मॉडेल — 15 सेकंदांपर्यंत" / bar "Kling 3.0" = 15 / ost "८–१५ सेकंद" | ❌ (outdated) | Kling 3.0 (Feb 2026) does go up to 15 s: https://mrem.bernama.com/viewsm.php?idm=53441. But **Kling 4.0** launched fully on 15 Oct 2026 and makes "up to 30 seconds in a single pass" (press release dated 19 Oct 2026): https://bernama.com/en/press/news.php?id=2622471, also https://cryptobriefing.com/kuaishou-kling-ai-video-model-hong-kong-ipo/. In December 2026, 3.0 is no longer "नवं", and 15 s is not today's top length. research.md wrongly marked Kling 4.0 as "do not use". | **Option A (preferred, current):** voiceover `आजचे AI व्हिडिओ छोटेच असतात. Google नुसार, Veo चे व्हिडिओ — 8 सेकंदांचे. Kling नुसार, त्यांचं नवं मॉडेल — 30 सेकंदांपर्यंत. मोठा व्हिडिओ? तुकडे जोडून!` spoken `आजचे एआय व्हिडिओ छोटेच असतात. गूगलनुसार, व्हिओचे व्हिडिओ — आठ सेकंदांचे. क्लिंगनुसार, त्यांचं नवं मॉडेल — तीस सेकंदांपर्यंत. मोठा व्हिडिओ? तुकडे जोडून!` ost `छोटे तुकडे: ८–३० सेकंद`, bar `{"label": "Kling 4.0", "value": 30}`, `"max": 32`. Add https://bernama.com/en/press/news.php?id=2622471 to `sources` and research.md, and change "Kling 3.0 घोषणा" in the description to "Kling 4.0 घोषणा". **Option B (keep 15):** drop "नवं" and say `Kling 3.0 — 15 सेकंदांपर्यंत` (spoken `क्लिंग थ्री पॉइंट ओ — पंधरा सेकंदांपर्यंत`). Option B is still a little stale next to "आजचे". |
| 15 | ShortClips | Longer videos are made by joining clips | ✅ | Veo/Flow scene extension; Kling chaining (reports linked in the search for #14) | — |
| 16 | Sound | "Google नुसार, Veo बोलणं आणि आजूबाजूचे आवाज स्वतः बनवतं" | ✅ | https://deepmind.google/models/veo/ ("generating all audio natively": sound effects, ambient, dialogue) | — |
| 17 | Sound | "आधी हे व्हिडिओ मुके असायचे" | ✅ (generalisation) | Veo 3 (2025) is presented as the first Veo with audio; the Sora 1 report (2024) has no audio; Sora 2 (Sep 2025) added it: https://openai.com/index/sora-2/ | — |
| 18 | WhoMakes | Veo, Kling, Runway, Meta Vibes make AI video | ✅ | Veo link above; https://runway.com/research/introducing-runway-gen-4.5 ; https://about.fb.com/news/2025/09/introducing-vibes-ai-videos/ | — |
| 19 | WhoMakes | "OpenAI चं Sora 2026 मध्ये बंद झालं" / label "Sora: बंद (२०२६)" | ✅ | Announced 24 Mar 2026 (app and API): https://www.cbsnews.com/news/sora-ai-openai-discontinues/ , https://npr.org/2026/03/25/g-s1-115055/openai-pulls-the-plug-on-sora-the-viral-ai-video-app-that-sparked-deepfake-concerns ; OpenAI's page: "As of April 26, 2026, the Sora product is no longer available": https://openai.com/index/sora-2/ | — |
| 20 | WhoMakes | Companies don't share the full recipe; "सोप्या भाषेत" most modern models are based on diffusion | ✅ (hedged) | Sora report: "Model and implementation details are not included"; Runway gives no architecture. The "most" claim is an inference and is correctly hedged with "सोप्या भाषेत". | — |
| 21 | Labels | Google's AI videos carry a hidden SynthID mark | ✅ | https://support.google.com/gemini/answer/16722517?hl=en ; https://deepmind.google/models/veo/ ("videos made with Veo will be marked with SynthID") | — |
| 22 | Labels | India's rule: big platforms must label AI videos | ✅ (simplified) | IT Amendment Rules 2026, notified 10 Feb, in force 20 Feb 2026. All intermediaries that enable SGI must label it, and large platforms (SSMIs) must also collect user declarations and label: https://www.nishithdesai.com/research-and-articles/hotline/technology-law-analysis/deepfakes-disclosure-and-due-diligence-unpacking-indias-sgi-amendments-15532 ; https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10 | Optional for accuracy: `भारतात नियम: प्लॅटफॉर्मनी AI व्हिडिओला लेबल लावायचं.` |
| 23 | Labels | "खूण नाही, म्हणजे खरा — असं नाही" (voiceover) | ✅ | Google help page: with no SynthID the content "could have been created by other AI systems" | — |
| 24 | Labels params | Quote card "खूण किंवा लेबल नाही ≠ व्हिडिओ खरा" credited "— Google SynthID मदत पान" | ⚠️ | The Google page talks only about the SynthID watermark. It says nothing about "labels" and gives no wording like this. Showing it as a quote misattributes it. | `"text": "SynthID खूण नाही ≠ AI नाही"`, `"highlight": ["AI नाही"]`, `"by": "— Google SynthID मदत पान (सारांश)"` |
| 25 | CheckBeforeForward | No sure test; check the source account; reverse image search a frame; wait before forwarding | ✅ (advice) | Consistent with the Google help page's limits; journalism tips cited in research.md | — |
| 26 | Description | Video Diffusion Models paper (2022) | ✅ | https://arxiv.org/abs/2204.03458 (Ho et al., 7 Apr 2022) | — |
| 27 | Description | Sora report (2024), Sora shut down (2026) | ✅ | See #12, #19 | — |
| 28 | Description | Channel voice = Google Chirp 3 HD; voice `mr-IN-Chirp3-HD-Charon` | ✅ | https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd (mr-IN supported; Charon is a voice) | — |
| 29 | Description | Cyber fraud helpline 1930 | ✅ | National Cyber Crime helpline (cybercrime.gov.in) | — |
| 30 | Description | "Kling 3.0 घोषणा" in the source list | ⚠️ (follows from #14) | See #14 | If Option A: `Kling 4.0 घोषणा` |

## voiceover vs spoken_voiceover numbers

| Scene | voiceover | spoken | OK |
|---|---|---|---|
| Part13Callback | भाग 13 | भाग तेरा | ✅ |
| ShortClips | 8 / 15 | आठ / पंधरा | ✅ (needs updating together if Option A: 30 → तीस) |
| WhoMakes | 2026 | दोन हजार सव्वीस | ✅ |
| Outro | भाग 15 | भाग पंधरा | ✅ |

Brand names are spelled out consistently (Veo→व्हिओ, Sora→सोरा, SynthID→सिंथ आयडी, Vibes→व्हाइब्स). No translation errors found in the Marathi technical terms (खरखर = noise, पॅटर्न, फ्लिप-बुक).

## Summary

- ❌ 1: Kling "नवं मॉडेल — 15 सेकंद" is outdated (Kling 4.0, Oct 2026, makes 30 s clips).
- ⚠️ 4 counted: #2 hook "माणूस नाही", #9 invented NEXT TOKEN percentages, #11 the "only patterns" line credited to OpenAI, #24 quote-card wording credited to Google. (#30 follows from #14.)

**Verdict: FAIL** (1 ❌, 4 ⚠️). Apply the fixes for #14, #2, #9, #11 and #24, then re-check.

---

## Re-check (2026-12-14)

Re-read the whole of `brief.json`: every scene's `voiceover`, `spoken_voiceover`, `ost` and `params`, plus title, description and sources.

### Earlier findings

| # | Earlier verdict | Now in brief | Re-check verdict | Evidence |
|---|---|---|---|---|
| 14 | ❌ Kling "नवं — 15 s" outdated | Option A applied: voiceover "Kling नुसार, त्यांचं नवं मॉडेल — 30 सेकंदांपर्यंत"; spoken "तीस"; ost "छोटे तुकडे: ८–३० सेकंद"; bar `Kling 4.0 = 30`, `max: 32`; Bernama 4.0 URL added to `sources` | ✅ resolved | https://bernama.com/en/press/news.php?id=2622471 (opened again: "officially launched on October 15", "up to 30 seconds in a single pass", dated 19/10/2026); independent: https://kling.ai/blog/kling-4-vs-3 (3–30 s for 4.0 vs 3–15 s for 3.0), https://letsdatascience.com/news/kling-ai-opens-kling-40-to-all-users-d9dc6422 . Saying "Kling नुसार" correctly marks it as the vendor's claim. |
| 30 | ⚠️ description "Kling 3.0 घोषणा" | "Kling 4.0 घोषणा" | ✅ resolved | as above |
| 2 | ⚠️ hook sub "माणूस नाही" | "कॅमेरा नाही, शूटिंग नाही" | ✅ resolved | — |
| 9 | ⚠️ invented NEXT TOKEN percentages | `"next": []` | ✅ resolved | — |
| 11 | ⚠️ "only patterns" credited to OpenAI | Voiceover and spoken match the suggested fix word for word. OpenAI is now credited only with the glass-shattering admission. | ✅ resolved | https://openai.com/index/video-generation-models-as-world-simulators/ |
| 24 | ⚠️ quote card misattributed | text "SynthID खूण नाही ≠ AI नाही", highlight "AI नाही", by "— Google SynthID मदत पान (सारांश)" | ✅ resolved | https://support.google.com/gemini/answer/16722517?hl=en |

### Numbers in voiceover vs spoken_voiceover (re-check)

| Scene | voiceover | spoken | OK |
|---|---|---|---|
| ShortClips | 8 / 30 | आठ / तीस | ✅ |
| ShortClips ost/params | ८–३० ; bars 8, 30 | — | ✅ (Devanagari digits in ost) |
| Part13Callback / WhoMakes / Outro | 13 / 2026 / 15 | तेरा / दोन हजार सव्वीस / पंधरा | ✅ |

### New checks on the changed parts

| # | Claim | Verdict | Evidence | Suggested fix |
|---|---|---|---|---|
| R1 | Veo bar = 8 s while Kling = 30 s, next to "आजचे" (today) | ✅ | Google Vertex AI docs still list 4/6/8 s per Veo 3.1 generation: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate-preview ; DeepMind Veo page "8 seconds". The 60 s claims on reseller pages are not Google's and were ignored. | — |
| R2 | `research.md` is out of step with the brief: row "Kling 4.0 … search only; dates conflict … low: do not use", pitfall "Kling 4.0 … unconfirmed. Do not mention.", beat 10 and "Numbers worth keeping" still say Kling 3.0 / 15 s. The project rule says every number in the script must appear in research.md with a source. | ⚠️ (documentation, not on screen) | The facts are right (see #14). Only the research file is stale. | In research.md: replace the Kling 4.0 row with "Kling 4.0: up to 30 s in a single pass; launched 15 Oct 2026 \| https://bernama.com/en/press/news.php?id=2622471 \| opened \| med-high (vendor claim)"; delete the "do not mention" pitfall; change beat 10 and "Numbers worth keeping" to "८ सेकंद (Veo), ३० सेकंद (Kling 4.0)". |
| R3 | Description: "पण AI ला पॅटर्न कळतात, भौतिकशास्त्र नाही" | ✅ (simplified) | It is no longer credited to OpenAI. It is a fair plain-language reading of OpenAI's and Runway's own lists of physics failures. | Optional, softer: "पण AI पॅटर्नवरून अंदाज लावतं, भौतिकशास्त्राचे नियम शिकून नाही." |

No new number mismatches, misattributions, superlatives or Marathi term errors were introduced.

### Re-check summary

- ❌ 0. All earlier ❌/⚠️ (#2, #9, #11, #14, #24, #30) are resolved in brief.json.
- ⚠️ 1: R2, research.md still marks Kling 4.0 "do not use" and lists 15 s. This is a documentation fix only and changes nothing on screen.

**Re-check verdict: PASS** (0 ❌, 1 ⚠️). Update research.md (R2) before publishing so the sources trail matches the script.
