# Fact-check: computer-basics-marathi

Checked: 2026-12-10, against the brief's `sources` plus independent sources. Read-only review; brief.json not edited.

## Claims

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|-------|-------|---------|----------|-----------------------|
| 1 | Hook / House map | "एक टॅप — आत सहा भाग" (CPU, RAM, स्टोरेज, GPU, मदरबोर्ड, पॉवर) | ✅ (analogy) | https://en.wikipedia.org/wiki/Motherboard , https://en.wikipedia.org/wiki/Computer_data_storage | None. Note: on a phone CPU and GPU sit on one chip (SoC) and power comes from a battery, but "सहा भागांची टीम" works as a role-based analogy. The hook is not exaggerated. |
| 2 | Clock GHz | 3 GHz = सेकंदाला ३०० कोटी टिक | ✅ | https://en.wikipedia.org/wiki/Clock_rate (1 GHz = 10^9 Hz; 3×10^9 = ३०० कोटी) | None |
| 3 | Clock GHz | जास्त टिक म्हणजे नेहमी जास्त वेग नाही | ✅ | https://en.wikipedia.org/wiki/Clock_rate (performance also depends on IPC and architecture) | None |
| 4 | Cores | "लॅपटॉपमध्ये साधारण 8 ते 10 कोअर" (counter: ८–10) | ⚠️ imprecise | https://www.apple.com/macbook-air/specs/ (M5 MacBook Air: 10 CPU cores); https://store.steampowered.com/hwsurvey/ (Nov 2026: 6 cores 27.1%, 8 cores 29.0%, 10–16 cores ~23% combined). Current Intel Core Ultra and AMD Ryzen AI laptop chips ship with 12–16 cores; budget laptops have 6–8. The 8–10 range leaves out a large share of the market at both ends. | voiceover: "एकाच वेळी काम करणारे आचारी म्हणजे कोअर. आजच्या लॅपटॉपमध्ये साधारण 6 ते 16 कोअर. पण प्रत्येक काम सगळे आचारी वापरत नाही." · spoken_voiceover: "…आजच्या लॅपटॉपमध्ये साधारण सहा ते सोळा कोअर…" · params: `value: 16`, `prefix: "६–"` |
| 5 | Cores | प्रत्येक काम सगळे कोअर वापरत नाही | ✅ | https://en.wikipedia.org/wiki/Multi-core_processor (gains depend on how parallel the software is) | None |
| 6 | RAM table / RAM forgets | RAM जलद, तात्पुरती; वीज गेली की रिकामी (volatile) → न सेव्ह केलेलं काम हरवू शकतं | ✅ | https://en.wikipedia.org/wiki/Random-access_memory ; https://en.wikipedia.org/wiki/Computer_data_storage (DRAM is volatile) | None |
| 7 | RAM forgets | लॅपटॉपमध्ये साधारण 8 ते 16 GB RAM | ✅ (holds for Dec 2026) | https://www.apple.com/macbook-air/specs/ (16 GB base); https://www.tomshardware.com/laptops/8gb-of-ram-is-back-on-laptops-companies-are-lowering-memory-offerings-to-make-affordable-notebooks-during-component-crisis ; https://www.digit.in/features/laptops/memory-crisis-dell-lenovo-to-limit-some-laptops-to-8gb-ddr5-ram-in-2026.html (the 2026 DRAM shortage brought 8 GB back to budget laptops) | None. Do not cite the Steam survey for this. It measures gaming PCs (32 GB at 37%), not typical laptops. |
| 8 | Storage godown | स्टोरेज वीज बंद असतानाही टिकतं (non-volatile) | ✅ | https://en.wikipedia.org/wiki/Computer_data_storage | None |
| 9 | Storage godown | फोनवरचे 128 GB बहुतेक वेळा स्टोरेजचे, RAM चे नाही | ✅ | Phone spec sheets list RAM (typically 4–16 GB) separately from storage (128 GB and up), e.g. https://en.wikipedia.org/wiki/Random-access_memory | None |
| 10 | SSD vs HDD | HDD मध्ये फिरणारी तबकडी; SSD मध्ये हलणारा भाग नाही | ✅ | https://en.wikipedia.org/wiki/Hard_disk_drive ; https://en.wikipedia.org/wiki/Solid-state_drive | None |
| 11 | SSD vs HDD | SSD "कित्येक पट वेगवान" | ✅ | https://www.tomshardware.com/features/ssd-vs-hdd-hard-drive-difference/2 (SATA SSD about 2–4× on sequential reads, NVMe 20–40×, random I/O hundreds of times) | None |
| 12 | SSD vs HDD (params) | HDD १००–३०० MB/s | ✅ | https://www.techspot.com/review/1956-storage-performance/ ; Seagate figures cited at https://www.enterprisestorageforum.com/hardware/ssd-vs-hdd-speed/ (7200 rpm 150–285 MB/s; 5400 rpm laptop drives about 100–140) | None. Inner disk zones drop to about 80 MB/s, so the range is fine as a typical band. |
| 13 | SSD vs HDD (params) | SSD ~५०० MB/s ते जास्त | ✅ | https://www.ibm.com/topics/nvme-vs-sata (SATA about 550 MB/s ceiling; NVMe several thousand MB/s) | None |
| 14 | GPU helpers | GPU = हजारो छोटे मदतनीस, सगळे एकाच वेळी; स्क्रीनचे लाखो पिक्सेल | ✅ | https://en.wikipedia.org/wiki/Graphics_processing_unit ; a 1080×2400 phone screen has about २६ लाख pixels | None. Phone GPUs have hundreds to low thousands of ALUs, so "हजारो" is right for PCs and acceptable for phones. |
| 15 | RTX 5090 cores | NVIDIA च्या मते RTX 5090 मध्ये 21,760 कोअर (ost २१,७६०) | ✅ | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/ (CUDA cores: 21760); https://en.wikipedia.org/wiki/GeForce_RTX_50_series | None. The claim is correctly attributed to NVIDIA, and the brief correctly says CUDA cores are simpler than CPU cores. |
| 16 | Roads power doors | मदरबोर्ड सगळे भाग जोडतो; पॉवर सप्लाय वीज; कीबोर्ड-माउस input, स्क्रीन output | ✅ | https://en.wikipedia.org/wiki/Motherboard ; https://en.wikipedia.org/wiki/Power_supply_unit_(computer) | None |
| 17 | Photo walk 1–2 | टॅप → स्टोरेज → RAM → CPU → GPU → स्क्रीन, "सेकंदाच्या छोट्या भागात" | ✅ (simplified, labelled "सोपं चित्र") | https://en.wikipedia.org/wiki/Computer_data_storage ; https://en.wikipedia.org/wiki/Graphics_processing_unit | None. JPEG decoding is often done by the CPU or a hardware decoder rather than the GPU. The script only says the GPU "रंगवतो" (draws), which is accurate. |
| 18 | Why GPU for AI | AI = अगणित साधे गुणाकार एकाच वेळी; छोटी AI कामं CPU पण करतो | ✅ | https://en.wikipedia.org/wiki/Graphics_processing_unit (GPGPU and matrix multiply-accumulate for neural networks) | Optional: phones also run small AI tasks on an NPU. Possible wording: "छोटी एआय कामं सीपीयू किंवा फोनमधली खास चिप पण करते, मोठ्यांसाठी जीपीयू." Not required. |
| 19 | Description | "माहिती डिसेंबर २०२६ पर्यंतची" | ✅ | Every dated figure was checked against sources as of Dec 2026 | None |

## voiceover vs spoken_voiceover number check

| Scene | voiceover | spoken_voiceover | Match |
|-------|-----------|------------------|-------|
| Clock GHz | 3 GHz, 300 कोटी | तीन गिगाहर्ट्झ, तीनशे कोटी | ✅ |
| Cores | 8 ते 10 | आठ ते दहा | ✅ (update both if fix #4 is applied) |
| RAM forgets | 8 ते 16 GB | आठ ते सोळा जीबी | ✅ |
| Storage godown | 128 GB | एकशे अठ्ठावीस जीबी | ✅ |
| RTX 5090 | RTX 5090, 21,760 | आरटीएक्स पन्नास नव्वद, एकवीस हजार सातशे साठ | ✅ |
| Outro | "एक टॅप…" | "एक टॅप!" | ✅ (punctuation only) |

Marathi technical terms are correct: गिगाहर्ट्झ, कोअर, तबकडी (platter), पिक्सेल, गुणाकार. No translation errors found.

## Notes (not factual errors)
- Sources: 11 of 14 are Wikipedia. The numbers that matter are backed by primary sources (NVIDIA, Apple), and I checked them against independent sources above. Consider adding one primary or independent source for HDD/SSD speeds, such as the Tom's Hardware or TechSpot link.
- Cores counter: `value: 10` with `prefix: "८–"` mixes a Devanagari prefix with the counter's digits. Check with `still` that the number renders as Devanagari, or at least consistently.

## Verdict
PASS: 0 ❌, 1 ⚠️ (laptop core count 8–10 is too narrow; suggested fix is 6–16).
