# Research: LLM Quantization (`llm-quantization-marathi`)

- **Target format:** 50–60 s Marathi + English YouTube Short (9:16, `archive` style)
- **Audience:** Curious 16-year-old / Indian developer / tech-curious Marathi speaker watching on a phone
- **Research checked:** 2026-12-27 (verified against primary arXiv papers, Hugging Face docs, and `ggml-org/llama.cpp`)

---

## 1. Core Story (9 Punchy Beats, ~55 s total)

1. **Beat 1 — Hook (0–4 s): The 140 GB Paradox**
   - A 70-billion-parameter AI model (like Llama 70B in FP16) needs **140 GB** of memory just to load its weights — that takes two ₹15–25 lakh data-center GPUs.
   - Yet people run that same AI offline on a MacBook or run 7B–8B models right on a regular laptop or phone. How? **LLM Quantization.**

2. **Beat 2 — What Is a Weight / Parameter? (4–10 s)**
   - Inside an LLM's "brain" are billions of tiny numbers called **weights** (parameters).
   - Normally, each weight is stored as a super-precise 16-bit or 32-bit decimal (floating-point number), like `0.38492715`. Multiply 70 billion of those by 2 bytes each → **140 GB**.

3. **Beat 3 — Home Analogy (10–16 s)**
   - Imagine making tea at home. Do you weigh sugar to `5.38492715` grams on a lab scale, or just take `5` grams (one spoon)? The tea tastes the same!
   - *(Alt analogy for visual contrast)*: A 4K RAW camera photo vs a crisp compressed photo — 4× smaller file, almost identical to the eye.
   - Quantization does the exact same thing to AI weights: **smart rounding** from long decimals to small integers.

4. **Beat 4 — The Precision Ladder & Exact Memory Math (16–24 s)**
   - Step down the bit ladder:
     - **FP32** = 4 bytes/weight → 7B = **28 GB**, 70B = **280 GB**
     - **FP16 / BF16** = 2 bytes/weight → 7B = **14 GB**, 70B = **140 GB**
     - **INT8** = 1 byte/weight → 7B = **7 GB**, 70B = **70 GB** (2× smaller)
     - **INT4** = 0.5 bytes/weight → 7B = **3.5 GB** (~4.2–4.4 GB in GGUF `Q4_K_M`), 70B = **35 GB** (~42–43 GB in `Q4_K_M`) — **4× smaller** than FP16!

5. **Beat 5 — How the Math Actually Maps Floats → Integers (24–31 s)**
   - You don't just chop off decimals blindly. Affine quantization maps a float range `[min, max]` onto a tiny integer grid (256 buckets for INT8, just 16 buckets for INT4) using two numbers: a **Scale ($S$)** and a **Zero-Point ($Z$)**.
   - Done mostly **after training** (PTQ — Post-Training Quantization, fast & cheap) or **during training** (QAT — Quantization-Aware Training, higher accuracy). Real-world formats you'll see on Hugging Face: **GGUF** (`llama.cpp`), **AWQ**, and **QLoRA / NF4** (4-bit NormalFloat, built for bell-curve weights).

6. **Beat 6 — Mid-Video Twist / Re-Hook: The Outlier Trap! (31–38 s)**
   - *Wait — if it's just rounding, why did naive quantization completely break big LLMs (>6.7B parameters)?*
   - Researchers (Dettmers et al., `LLM.int8()`) discovered **emergent outlier features**: roughly **0.1%** of values in large LLMs are up to **20× larger** than normal values.
   - One giant outlier stretches the integer ruler so wide that the other 99.9% of weights get crushed into the same 1–2 buckets → the AI talks gibberish!

7. **Beat 7 — The Clever Fix: Protecting the VIP ~1% (38–44 s)**
   - **LLM.int8()** splits the math: keep the tiny ~0.1% outliers in 16-bit, run the other 99.9% in 8-bit.
   - **AWQ (Activation-aware Weight Quantization)** goes even smarter for 4-bit: look at activations to find the **~1% most salient weights** and scale them up before quantizing — no slow mixed-precision hardware needed!

8. **Beat 8 — Real-World Payoff: Why It's Also Faster (44–51 s)**
   - Generating each word in an LLM is **memory-bandwidth bound**: the GPU/CPU spends most of its time just hauling weights from RAM/VRAM, not doing math.
   - 4× smaller weights = far fewer bytes moved per token → **~4× less VRAM**, **2–3× faster token generation** (up to >3× with fused kernels like AWQ/TinyChat on RTX 4090 / Jetson Orin), with typically **<1–2% accuracy drop** (97–99%+ recovery).
   - That's how Llama, Qwen, or Gemma run **100% offline** on your laptop, Mac, or phone.

9. **Beat 9 — Loop / CTA (51–56 s)**
   - Next time you download a `Q4_K_M` or `AWQ` model, you know the math shrinking a supercomputer into your pocket.
   - Follow **मराठी सेन्स** — आणि आता तुम्हाला कळलंय की... *(loops straight back into Beat 1: "...140 GB चा AI मेंदू एका साध्या लॅपटॉपमध्ये कसा बसतो!")*

---

## 2. Verified Facts Table

| Claim | Exact Number / Date | Source URL (`https`) | Confidence |
|---|---|---|---|
| **Memory per parameter by precision**: FP32 = 4 B, FP16/BF16 = 2 B, INT8 = 1 B, INT4 = 0.5 B (raw weights) | 7B: 28 / 14 / 7 / 3.5 GB; 8B: 32 / 16 / 8 / 4 GB; 70B: 280 / 140 / 70 / 35 GB | https://huggingface.co/docs/transformers/quantization/overview | High |
| **Affine quantization formula**: maps float `[val_min, val_max]` to integer `[q_min, q_max]` via Scale $S$ and Zero-Point $Z$; INT8 = 256 levels, INT4 = 16 levels | $S = (val_{max}-val_{min})/(q_{max}-q_{min})$; 256 vs 16 discrete values | https://huggingface.co/docs/transformers/quantization/concept_guide | High |
| **Emergent outlier features in LLMs**: appear systematically above **~6.7B parameters**; up to **20× larger** magnitude; **~0.1%** of values; zeroing them spikes perplexity **600–1000%** | >6.7B params, ~0.1% values, 20× magnitude (Aug 2022) | https://arxiv.org/abs/2208.07339 | High |
| **`LLM.int8()` mixed-precision decomposition**: vector-wise INT8 for 99.9% of features + FP16 for the ~0.1% outlier dimensions (>6.0 threshold), cutting memory in half with zero degradation up to 175B | 99.9% INT8 + 0.1% FP16; up to 175B params (Aug 2022) | https://arxiv.org/abs/2208.07339 | High |
| **`QLoRA` & 4-bit NormalFloat (NF4)**: fine-tunes a **65B** model on a **single 48 GB GPU** (vs >780 GB standard 16-bit training) using NF4 + double quantization + paged optimizers; Guanaco hits **99.3%** of ChatGPT on Vicuna | 65B on 48 GB GPU; NF4; 99.3% Vicuna (May 2023) | https://arxiv.org/abs/2305.14314 | High |
| **`AWQ` (Activation-aware Weight Quantization)**: protecting just **1% salient weights** (chosen by activation magnitude, not weight magnitude) via per-channel scaling avoids mixed-precision overhead and prevents 4-bit accuracy collapse | 1% salient weights; W4A16 (Jun 2023) | https://arxiv.org/abs/2306.00978 | High |
| **Decode is memory-bandwidth bound & AWQ/TinyChat speedup**: single-user LLM decoding has ~1 FLOP/byte arithmetic intensity; AWQ + TinyChat fused 4-bit kernels achieve **>3× (up to ~3.2–3.9×)** speedup over HF FP16 on RTX 4090 and Jetson Orin | >3× speedup over FP16 on RTX 4090 & Jetson Orin (Jun 2023) | https://arxiv.org/abs/2306.00978 | High |
| **GGUF `Q4_K_M` real-world footprint**: mixed-precision K-quant super-blocks average **~4.8–4.9 bits per weight (bpw)** (higher precision on sensitive layers), so 7B ≈ 4.2–4.4 GB and 70B ≈ 42–43 GB | ~4.85 bpw average in `llama.cpp` | https://github.com/ggml-org/llama.cpp | High |
| **4-bit accuracy retention on modern LLMs (e.g., Llama 3 8B/70B W4A16)**: typically **<1–2%** absolute drop on MMLU / OpenLLM benchmarks (**97–99%+ recovery** of FP16 baseline) | 97–99%+ recovery (<1–2% drop) | https://huggingface.co/docs/transformers/quantization/overview | Med-High |

---

## 3. Three Marathi Hook Angles (≤ 12 words each)

1. **Surprising Number:**
   > **"140 GB चा AI मेंदू साध्या लॅपटॉपमध्ये कसा बसतो?"** *(9 words)*
2. **Contradiction:**
   > **"AI चे 75% डेटा काढूनही तो तेवढाच हुशार कसा राहतो?"** *(10 words)*
3. **Direct Question:**
   > **"₹20 लाखांचा AI सुपरकॉम्प्युटर तुमच्या फोनमध्ये कसा चालतो?"** *(8 words)*

---

## 4. Visual Ideas per Beat (Tailored for `archive` Style Templates)

*Canvas alternation plan (rule: never two `void` scenes in a row): `paper → void → paper → void → paper → red → void → paper → void`.*

| Beat | Template | Canvas | Visual Concept & Archive Annotations |
|---|---|---|---|
| **1. Hook (140 GB Paradox)** | `html:archive_type` | `paper` | Giant kinetic type: `140 GB AI` → red marker **strike** through `140 GB`, handwritten note `+ arrow`: `35 GB मध्ये बसतो!`, blinking cursor + `scribble` SFX. |
| **2. What Is a Weight?** | `html:archive_3d` (`cube_core`) | `void` | 3D rotating AI brain cube surrounded by orbiting floating-point decimals (`0.38492715`, `-1.72940183`, `0.00491822`) snapping into view with `shutter` SFX. |
| **3. Home Analogy (Sugar / Tea)** | `html:archive_type` or `html:archive_sketch` (`steps`) | `paper` | Two-step hand-drawn red-marker comparison: `5.384927g` (red **strike**) → `5g = 1 चमचा` (red **circle** + handwritten note `"चव तीच!"`). |
| **4. Precision Ladder (Memory Math)** | `html:bar_chart` *(styled in archive palette)* | `void` | 4 bars shrinking dramatically for a 70B LLM: `FP32: 280 GB` → `FP16: 140 GB` → `INT8: 70 GB` → `INT4: 35 GB` (highlighted in `#B81D24` crimson, `4× लहान!`). |
| **5. Float → Int Mapping + Formats** | `html:flow_chain` | `paper` | Horizontal/vertical pipeline with streaming data packets: `FP16 (0.3849...)` → `Scale (S) + Zero (Z)` → `INT4 (16 buckets)` → `GGUF / AWQ / NF4`. |
| **6. The Twist: Outlier Trap!** | `html:archive_sketch` (`curve` or `grid`) | `red` | Dramatic canvas shift to `#B81D24` red! Grid of normal small weights with **1 giant spiking outlier (`20×!`)** stamped and circled; red warning note `"0.1% = सगळं बिघडतं!"` + `thud` SFX. |
| **7. The Fix: Protect the VIP 1%** | `html:archive_3d` (`split_3d`) or `html:archive_duo` | `void` | 3D VS split: Left = `Naive Round` (crushed/broken) vs Right = `LLM.int8() / AWQ` (`99% → INT4`, `1% VIP → Protected!`). |
| **8. Real-World Speed & Offline AI** | `html:archive_sketch` (`steps`) or `html:archive_pixels` | `paper` | 3 crisp 8-bit/stamped takeaways popping in on beats: `4× कमी VRAM` (`pop`) → `2–3× वेगवान` (`shutter`) → `ऑफलाईन लॅपटॉप/फोन` (`ding`), with a mini memory-highway note (`Memory-Bound`). |
| **9. Loop / CTA** | `html:archive_type` | `void` | Clean closing punchline with crimson underline on `Quantization`, handwritten note `"मराठी सेन्स फॉलो करा"`, seamless verbal handoff back to Scene 1 (`140 GB...`). |

---

## 5. Pitfalls (What NOT to Claim)

- **Do NOT claim "zero accuracy loss" for 4-bit quantization.** While `LLM.int8()` achieves near-zero degradation at 8-bit, 4-bit quantization (AWQ, GPTQ, GGUF `Q4_K_M`) always introduces a small rounding error — typically **<1–2% drop** on standard benchmarks (and can be noticeably worse on niche coding, exact math, or long-context needle tasks if pushed to 2-bit/3-bit). Say *"अत्यल्प (~1–2%) फरक"* or *"जवळपास तीच अचूकता"*.
- **Do NOT claim "4× faster on every GPU/CPU."** Weight-only 4-bit quantization cuts memory by ~4×, which speeds up **memory-bandwidth-bound** single-user decoding by **~2–3×** (up to >3× with fused kernels like TinyChat/AWQ). However, on **compute-bound** workloads (large batch sizes or long prompt prefill), dequantization overhead can make 4-bit *slower* than FP16 unless hardware supports native INT4/FP4 tensor cores.
- **Do NOT forget KV cache & overhead in exact VRAM claims.** `70B × 0.5 B = 35 GB` is **raw weights only**. Real-world GGUF `Q4_K_M` (~4.85 bpw) is **~42–43 GB** on disk, plus KV cache and runtime buffers. Be clear: *"फक्त weights साठी ~35 GB (प्रत्यक्षात ~42 GB)"* or *"~4× कमी मेमरी"*.
- **Do NOT confuse Quantization with Pruning or Distillation.** Quantization keeps *all* 70 billion parameters — it only reduces the *bit-width (precision)* of each number. It does **not** delete neurons or layers.
- **Do NOT claim a 70B model runs comfortably on a budget smartphone.** 7B–8B 4-bit models (~4–5 GB) run on modern 8–12 GB phones and standard laptops; 70B 4-bit (~35–43 GB) runs on high-RAM workstations (e.g., 64 GB MacBook Pro or a single 48 GB GPU). Keep the 7B vs 70B distinction honest!

---

## 6. Viral Curiosity & Retention Triggers (3-Trigger Test)

- **Personal Stakes:**
  - Paying ₹1,700+/month for cloud AI APIs or worrying about private code/documents leaving your device? Quantization is the exact technology letting Indian students, developers, and creators run powerful open-weight AI (Llama, Qwen, Gemma) **100% free and offline** on their existing laptop or phone over the next 12 months.
- **3 Thumbnail / OST Triggers (≤ 4 words each):**
  1. `140 GB → 35 GB!` *(4 words/tokens)*
  2. `0.1% ने AI तुटतो!` *(4 words)*
  3. `4× छोटा, 3× वेगवान!` *(4 words)*
- **3 Mid-Video Re-Hooks (Pattern Interrupts):**
  - **~25% (entering Precision Ladder):** *"पण फक्त आकडे छोटे करून काम भागतं का? पुढचा आकडा बघा..."*
  - **~55% (entering Outlier Trap):** *"पण थांबा — सरळ राउंडिंग केलं तर मोठा AI वेडंवाकडं का बोलतो?"*
  - **~80% (entering Speed Payoff):** *"आणि कमाल म्हणजे — आकार छोटा झाल्यावर AI फक्त बसत नाही, तर ३ पट वेगवानही होतो! का?"*
- **Long-Form Expansion Angle (8–12 min Deep Dive):**
  - *"तुमच्या लॅपटॉपवर स्वतःचा Offline ChatGPT कसा चालवायचा? (GGUF vs AWQ vs QLoRA + Live Benchmark)"* — hands-on walkthrough running `llama.cpp` / Ollama, comparing `FP16` vs `Q8_0` vs `Q4_K_M` vs `Q2_K` live on screen (tokens/sec, VRAM, and exact Marathi/coding quality).
