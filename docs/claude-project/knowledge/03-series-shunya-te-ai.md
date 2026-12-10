# 03 Series: शून्य ते AI (6 parts, ~2.5–3 min each)

Cartoon, white background, Gappu in half mode explaining with hands, slow simple Marathi, channel `marathi_sense`.
Source of truth: `factory/series/zero_to_ai.py` (edit + rerun; don't hand-edit one brief).
Voice: Google Chirp 3 HD `mr-IN-Chirp3-HD-Charon` (male). Female option: `mr-IN-Chirp3-HD-Kore`.

| Part | id | Covers | New template |
|---|---|---|---|
| १ | zero-to-ai-01-bits | switch=bit, binary counting, byte, A=65, क=2325 (Unicode), pixels RGB, KB/MB/GB | binary_count |
| २ | zero-to-ai-02-logic-gates | transistor, NOT/AND/OR/XOR, truth table, 1+1=10, half adder, full adders chained, RTX 5090 ≈ 92.2 bn transistors | logic_gates |
| ३ | zero-to-ai-03-cpu | program, fetch→decode→execute→store, ALU, clock (5 GHz = 500 कोटी), RAM, cache, cores | — |
| ४ | zero-to-ai-04-machine-learning | rules vs examples, data points, line fit, loss, gradient descent (hill analogy), test set, overfitting | learn_line |
| ५ | zero-to-ai-05-neural-networks | neuron (rain example: z=1.1 → 75%), weights, bias, sigmoid, layers, backprop, GPU, AlexNet 2012 | neuron_math |
| ६ | zero-to-ai-06-chatgpt | tokens, meaning map (king/queen), पान = पर्ण/पृष्ठ context, attention to earlier words, transformer 2017, next-token probability, GPT-3 175 bn weights, RLHF, hallucination | word_map |

Fact-check: independent fact-checker found and fixed issues (half adder chaining, आंबा/आंबला example, GPT-3 size,
brain neuron count, AlexNet wording, attention = earlier words). Notes in each `explainers/<id>/factcheck.md`.
Status: silent drafts rendered; Part 1 real Google voice generated on the Mac; full builds pending.
