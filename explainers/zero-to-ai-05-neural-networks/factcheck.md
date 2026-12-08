# Fact-check: zero-to-ai-05-neural-networks

Checked 2026-12-08. The Neuron, Weights, Sum and Squash scenes were checked against the defaults in `explainer/html/templates/neuron_math.js`. Inputs 0.9/0.6/0.2 with weights 2/1/−1.5 and bias −1 give z = 1.1, and sigmoid(1.1) = 0.750, which shows as 75%. The voiceover numbers ("दोन", "एक", "उणे", "एक पूर्णांक एक", "पंचाहत्तर टक्के") match.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Brain | "मेंदूत कोट्यवधी पेशी (न्यूरॉन)" | ⚠️ understated by about 100× (≈86 billion = 8,600 crore) | 86.1 ± 8.1 billion neurons: https://pubmed.ncbi.nlm.nih.gov/19226510/ | "आपल्या मेंदूत अब्जावधी पेशी असतात, त्यांना न्यूरॉन म्हणतात. ..." (rest unchanged) |
| Neuron / Weights / Sum / Squash | Weighted sum + bias → sigmoid → 75% | ✅ | values in the template | none |
| Layers | Layered feed-forward flow | ✅ | | none |
| Features | Early layers find edges, middle layers parts, late layers objects | ✅ (typical for CNNs; "असं दिसतं" hedges it) | | none |
| Learn | "चूक कमी होईल अशी प्रत्येक वजन थोडं-थोडं बदला" | ⚠️ grammar (वजन is neuter) | | "...चूक कमी होईल असं प्रत्येक वजन थोडं-थोडं बदला." |
| Backprop | The error is sent backwards to find each weight's share | ✅ | | none |
| GPU | A GPU has thousands of small cores | ✅ | RTX 5090: 21,760 shader ALUs: https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review | none |
| GPU | "2012 मध्ये AlexNet ने GPU वर शिकून दाखवलं, आणि AI ची लाट सुरू झाली" | ⚠️ attribution | AlexNet (2 × GTX 580) won ILSVRC-2012 by more than 10.8 pp. It was not the first GPU-trained network (Cireșan 2011, Raina 2009). It started the *deep-learning* wave; AI as a field is decades older: https://en.wikipedia.org/wiki/AlexNet | "दोन हजार बारामध्ये अलेक्सनेटने जीपीयूवर शिकून फोटो ओळखण्याची स्पर्धा मोठ्या फरकाने जिंकली, आणि डीप लर्निंगची लाट सुरू झाली." |

Verdict: FAIL (0 ❌, 3 ⚠️, which is more than 2). All three fixes are one-line wording changes.

## Fixes applied
All ❌ and ⚠️ items above were applied word-for-word in `factory/series/zero_to_ai.py` and the brief regenerated. Status: PASS after fixes.
