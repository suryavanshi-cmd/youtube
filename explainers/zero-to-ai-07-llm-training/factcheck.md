# Fact-check: zero-to-ai-07-llm-training

Checked: 2026-12-13 · Brief: `explainers/zero-to-ai-07-llm-training/brief.json`
Scope: title, description, every scene's `voiceover`, `spoken_voiceover`, `ost` and `params`, plus whether each cited source supports its claim.

## Claims

| # | Where | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | title, S1 vo/ost/params, S9 vo | Llama 3.1 was pretrained on about 15 trillion tokens ("15 ट्रिलियन शब्द-तुकडे") | ✅ | HF card: "pretrained on ~15 trillion tokens" https://huggingface.co/meta-llama/Llama-3.1-405B ; paper: "about 15T multilingual tokens" / 405B "on 15.6T text tokens" https://arxiv.org/html/2407.21783v3 | None. "तुकडे" for tokens is a fair gloss. |
| 2 | S1 vo | "15 ट्रिलियन शब्द-तुकडे वाचून — AI बोलायला शिकतो!" says "AI" in general and that pretraining alone teaches it to "talk". 15T is Llama 3.1's number. Pretraining teaches next-word prediction; chat behaviour comes from later fine-tuning. | ⚠️ | Same as #1. The paper describes separate pre-training and post-training stages: https://arxiv.org/abs/2407.21783 | Optional: vo "15 ट्रिलियन शब्द-तुकडे वाचून — AI भाषा शिकतो!" / spoken "पंधरा ट्रिलियन शब्द-तुकडे वाचून — एआय भाषा शिकतो!" (title can stay; the on-screen sub already names Llama 3.1) |
| 3 | S1 params.sub | "टोकन · Llama 3.1 (२०२४)" | ✅ | Release date July 23, 2024 (HF card) | None |
| 4 | S2 vo/params | 405 billion weights ("405 अब्ज नॉब्स"), Llama 3.1 405B, Meta, 2024 | ✅ | Paper abstract: "dense Transformer with 405B parameters" https://arxiv.org/abs/2407.21783 (HF metadata shows 406B, but 405B is the official name) | None |
| 5 | S2 vo | "सगळे उलटसुलट" meaning the weights start random | ✅ | Standard practice (random initialisation). The cited sources don't state it explicitly, but it is general knowledge and works as an analogy. | None |
| 6 | S3 vo | "चुकलास, तर एक आकडा मिळतो: loss" implies loss exists only when the guess is wrong. In fact cross-entropy loss is computed for every prediction and is above zero even for a correct guess made with less than 100% confidence. | ⚠️ | Standard definition of the next-token cross-entropy objective. The Llama 3 paper trains on next-token prediction: https://arxiv.org/html/2407.21783v3 | vo: "पुढचा शब्द ओळख. प्रत्येक अंदाजाला एक आकडा मिळतो: loss. चूक जितकी मोठी, तितका तो मोठा. पण तो कमी कसा करायचा?" / spoken: "पुढचा शब्द ओळख. प्रत्येक अंदाजाला एक आकडा मिळतो: लॉस. चूक जितकी मोठी, तितका तो मोठा. पण तो कमी कसा करायचा?" |
| 7 | S3 params | Next-token probabilities (गर्दी 0.55 / पाणी 0.35 / चिखल 0.04) | ✅ | Illustrative and not presented as data. They sum to 0.94 (rest is other words), which is fine. | None |
| 8 | S4 vo/ost | Downhill-in-fog analogy; "गणित प्रत्येक नॉबला सांगतं: या दिशेला, थोडंसं" (gradient descent plus backprop) | ✅ | Standard description of gradient descent | None |
| 9 | S5 vo | One step changes almost nothing, and it is repeated over trillions of tokens | ✅ | Consistent with 15.6T-token pretraining (paper) | None |
| 10 | S6 vo/ost/params | "2024 मध्ये Meta ने Llama साठी — 16 हजारांपर्यंत GPU", label "H100 GPU (पर्यंत)" | ✅ | Paper §3.3.1: "Llama 3 405B is trained on up to 16K H100 GPUs" https://arxiv.org/html/2407.21783v3 ; independent: 16,384 H100 cluster https://www.tomshardware.com/tech-industry/artificial-intelligence/faulty-nvidia-h100-gpus-and-hbm3-memory-caused-half-of-the-failures-during-llama-3-training-one-failure-every-three-hours-for-metas-16384-gpu-training-cluster | None. 16,384 → 16,000 with "पर्यंत" is acceptable rounding. |
| 11 | S7 vo/ost/params | "54 दिवसांच्या नोंदीत, काम — तब्बल 466 वेळा थांबलं" | ✅ | Paper §3.3.4: "During a 54-day snapshot period of pre-training, we experienced a total of 466 job interruptions" (47 planned, 419 unexpected); independent: https://datacenterdynamics.com/en/news/meta-report-details-hundreds-of-gpu-and-hbm3-related-interruptions-to-llama-3-training-run | None. "थांबलं" covers both planned and unexpected stops, so it is correct. |
| 12 | S8 vo/params | DeepSeek's own claim for the final run is $5.6M ("56 लाख डॉलर"), bar 5.6 M$ | ✅ | "Assuming the rental price of the H800 GPU is $2 per GPU hour, our total training costs amount to only $5.576M… include only the official training… excluding the costs associated with prior research and ablation experiments" https://arxiv.org/html/2412.19437v2 ; independent: https://heise.de/-10267795 | None. $5.576M = 55.76 lakh, so 56 lakh is correct, and it is correctly labelled as the company's claim. |
| 13 | S8 params bar | GPT-4 is about $40M (Epoch estimate) | ✅ | "GPT-4 has the largest amortized hardware and energy cost, at $40M" https://arxiv.org/html/2405.21015v2 | None. Note: a later Epoch/AI Index cloud-price figure is about $78M. The chart title "वेगवेगळ्या पद्धती" already warns that methods differ, so this is acceptable. |
| 14 | S8 vo/params | Grok 4 is about $490M, Epoch estimate ("सुमारे 49 कोटी डॉलर") | ✅ | Epoch: median estimate $490M (rental and amortized methods) https://epoch.ai/data-insights/grok-4-training-resources ; independent: https://mezha.ua/en/news/grok-4-costs-490-million-usd-304898/ | None. 490M = 49 कोटी is correct, and it is labelled as an estimate. |
| 15 | S8 ost/params.title | "खर्च (२०२४-२५ चे आकडे)", "शेवटचा ट्रेनिंग रन · मिलियन $ · वेगवेगळ्या पद्धती" | ✅ | Sources date from 2024 (2405.21015, 2412.19437) and 2025 (Epoch Grok 4, Sept 2025). All three figures are for the final run only. | None |
| 16 | description | Summary of the loop; sources named as Meta Llama 3.1, DeepSeek's own claim (final run only, prior research excluded), Epoch AI; "माहिती डिसेंबर २०२६ पर्यंतची" | ✅ | As in #1–#14. The script makes no "largest/most expensive" superlative, so newer 2026 models don't make it wrong. | None |
| 17 | S9 vo/params | "शून्य ते AI, भाग 7" / "भाग ७: LLM ट्रेनिंग" | ✅ | Matches the brief id and series | None |
| 18 | all scenes | `spoken_voiceover` vs `voiceover` numbers: 15=पंधरा, 405=चारशे पाच, 2024=दोन हजार चोवीस, 16 हजार=सोळा हजार, 54=चौपन्न, 466=चारशे सहासष्ट, 56 लाख=छप्पन्न लाख, 49 कोटी=एकोणपन्नास कोटी, 7=सात | ✅ | Each one checked | None |

## Source-to-claim check

| Source | Supports | OK? |
|---|---|---|
| https://huggingface.co/meta-llama/Llama-3.1-405B | ~15T tokens, 405B, release July 2024 | ✅ |
| https://arxiv.org/abs/2407.21783, https://arxiv.org/html/2407.21783v3 | 15T/15.6T tokens, 405B, up to 16K H100, 466 interruptions in 54 days | ✅ |
| https://arxiv.org/abs/2412.19437, https://arxiv.org/html/2412.19437v2 | $5.576M final run, $2/H800-hr, excludes prior research | ✅ |
| https://arxiv.org/html/2405.21015v2 | GPT-4 $40M amortized hardware + energy | ✅ |
| https://epoch.ai/data-insights/grok-4-training-resources | Grok 4 ~$490M median estimate | ✅ |

## Non-factual notes (not counted in verdict)
- `ost` headlines correctly use Devanagari digits. The `counter_stat` values (405, 16000, 466) are rendered by the template. If that template uses the Kalam font, check in a `still` that the Latin 5 in 405 and 16000 doesn't look like ऽ.
- `rights_confirmed` and `synthetic_media_reviewed` are false. The owner must confirm these before publishing.

## Summary
❌ 0 · ⚠️ 2 (#2 hook wording "AI बोलायला शिकतो", #6 loss shown as appearing only when wrong) · all numbers verified against primary and independent sources.

**VERDICT: PASS** (no ❌, 2 ⚠️). Applying the two optional rewordings is recommended but not required.
