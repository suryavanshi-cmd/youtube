# computer-basics-marathi — research (checked 2026-12-10)

Format: Deep Short, up to 180 s, 15-18 scenes, channel marathi_sense. Angle: "map of the whole computer" for absolute beginners.
Not repeated: fastest chips 2026 (fastest-cpu-gpu-2026), GPU internals/SMs/warps (gpu-deep-dive), CPU internals (zero-to-ai-03-cpu).
Keep CPU/GPU analogies to one line each; spend time on the MAP and the WALKTHROUGH.

## 1. Core story (8 beats; scenes in brackets)

One house analogy, held constant all video (matches STRATEGY §4): **घर = संगणक**.
- CPU = आचारी (chef), RAM = ओट्यावरची/स्वयंपाकाची टेबल, storage = गोडाऊन/कपाट, GPU = हजार मदतनीस,
  motherboard = घरातले रस्ते, power supply = वीज जोडणी/मीटर, input/output = दार-खिडकी.

1. **Hook + map** [1-2]: A computer looks like one thing, but it is a team of 6 parts. Promise: by the end you will see
   what happens in the 1 second after you tap a photo.
2. **CPU = chef** [3-4]: Does the steps one by one, very fast. Cores = number of chefs (laptop: ~8-10). GHz = beats per second;
   3 GHz = 3 billion beats every second.
3. **RAM = working table** [5-6]: Whatever you are using right now sits here; very fast; wipes clean when power goes off (volatile).
   Typical 8-16 GB.
4. **Storage = godown** [7-8]: SSD/HDD keeps things even with power off. SSD (flash, no moving parts) is much faster than HDD (spinning disk).
5. **GPU = 1000 helpers** [9-10]: Thousands of small helpers do many small jobs together: pixels on the screen, and AI maths.
   Example: RTX 5090 has 21,760 cores vs ~8-10 on a laptop CPU.
6. **Motherboard + power + input/output** [11-12]: Board = roads linking all parts; power supply turns wall current into small steady current;
   keyboard/mouse/touch = input, screen/speaker = output.
7. **Walkthrough: open a photo** [13-16] (one scene each): tap -> storage finds the photo file -> copy to RAM -> CPU organises the job
   ("decode") -> GPU paints pixels -> screen shows it. All of this in a fraction of a second.
8. **Why GPUs matter for AI + outro** [17-18]: AI = huge number of simple multiplications at once -> exactly what a GPU's many helpers do.
   Callback to hook; CTA (next: how AI learns / series "संगणक कसा चालतो").

## 2. Facts table

| # | Claim | Exact number / date | Source | Confidence |
|---|---|---|---|---|
| 1 | RAM is volatile: loses contents when power is removed | Wikipedia: "Both static and dynamic RAM are considered volatile, as their state is lost when power is removed" | https://en.wikipedia.org/wiki/Random-access_memory | high |
| 1b | Same: RAM = primary storage, volatile; storage (HDD/SSD) = secondary, non-volatile | same, plus data must be moved to primary storage before the CPU can use it | https://en.wikipedia.org/wiki/Computer_data_storage | high |
| 2 | RAM access is in nanoseconds, storage in milliseconds (RAM far faster) | ns vs ms (rough: ~a million times in raw access time; say "खूप पटीने", do not state a ratio) | https://en.wikipedia.org/wiki/Computer_data_storage | med (qualitative use only) |
| 3 | Most common RAM in surveyed gaming PCs | 16 GB = 41.39%, 32 GB = 37.38% (Steam survey, Nov 2026; gamers skew high) | https://store.steampowered.com/hwsurvey/ | high for survey, med as "typical" |
| 4 | Current MacBook Air base config: 10-core CPU, 16 GB memory, 512 GB SSD (Apple M5; 13-inch has 8-core GPU, 15-inch 10-core GPU) | Apple page read 2026-12-10 | https://www.apple.com/macbook-air/specs/ | high (vendor spec) |
| 5 | Windows 11 minimum: 1 GHz or faster, 2+ cores, 4 GB RAM, 64 GB storage | Microsoft | https://support.microsoft.com/en-us/windows/windows-11-system-requirements-86c11283-ea52-4782-9efd-7674389a7ba3 | high (this is a minimum, not "typical") |
| 6 | Typical core counts of gaming PCs: 8 cores 29.00%, 6 cores 27.13% | Steam survey Nov 2026 | https://store.steampowered.com/hwsurvey/ | high for survey |
| 7 | Multi-core: 2+ separate CPUs ("cores") on one chip that run instructions at the same time; quad-core standard by mid-2010s, 6-core mainstream since late 2010s | Wikipedia | https://en.wikipedia.org/wiki/Multi-core_processor | high |
| 8 | GHz = billion cycles per second; 3 GHz = 3 billion cycles/s (~0.33 ns each). Clock rate is only a rough indicator | Wikipedia | https://en.wikipedia.org/wiki/Clock_rate | high |
| 8b | Fastest clock example: Intel i9-14900KS 6.2 GHz boost (2024) | Wikipedia (use only if needed) | https://en.wikipedia.org/wiki/Clock_rate | med |
| 9 | CPU repeats fetch -> decode -> execute; higher clock = more instructions per second but more power and heat | Wikipedia | https://en.wikipedia.org/wiki/Central_processing_unit | high |
| 10 | SSD sequential speed: SATA ~500 MB/s; PCIe NVMe Gen5 up to ~15,000 MB/s. HDD ~100-300 MB/s | Wikipedia SSD | https://en.wikipedia.org/wiki/Solid-state_drive | high (ranges) |
| 11 | Random access: SSD ~0.05-0.2 ms (SATA ~0.5-0.6 ms); HDD ~2.9-12 ms | Wikipedia SSD | https://en.wikipedia.org/wiki/Solid-state_drive | med (ranges) |
| 12 | SSD has no moving parts; HDD uses spinning platters (5,400 or 7,200 rpm in consumer drives) and a moving head; both non-volatile | Wikipedia SSD + HDD | https://en.wikipedia.org/wiki/Hard_disk_drive | high |
| 13 | RTX 5090: 21,760 CUDA cores, 32 GB GDDR7, boost 2.41 GHz | NVIDIA product page (vendor) | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/ | high (vendor spec) |
| 13b | RTX 5090 released 2025-01-30, launch MSRP $1,999 (CUDA cores confirmed 21,760) | Wikipedia | https://en.wikipedia.org/wiki/GeForce_RTX_50_series | high (2 sources for cores) |
| 14 | GPU: many independent calculation units (hundreds to thousands), suited to "embarrassingly parallel" work; widely used for AI training because of linear-algebra speed; Tensor Cores since Volta (2017); most top TOP500 supercomputers use GPUs | Wikipedia | https://en.wikipedia.org/wiki/Graphics_processing_unit | high |
| 15 | Motherboard = main circuit board linking CPU, memory, peripheral connectors; distributes power from the PSU | Wikipedia | https://en.wikipedia.org/wiki/Motherboard | high |
| 16 | PSU converts mains AC to low-voltage regulated DC; desktop PCs ~250 W to 1000 W+ | Wikipedia | https://en.wikipedia.org/wiki/Power_supply_unit_(computer) | high |
| 17 | Startup: a small non-volatile program (BIOS) loads a larger program from storage into RAM | Wikipedia | https://en.wikipedia.org/wiki/Computer_data_storage | high |
| 18 | When RAM is full, OS moves least-used pages to storage ("swap") - explains why a full RAM feels slow | Wikipedia | https://en.wikipedia.org/wiki/Computer_data_storage | high |

Notes on numbers for the script:
- Safe laptop line: "आजच्या लॅपटॉपमध्ये साधारण ८ ते १६ जीबी रॅम" (Apple base 16 GB; Windows 11 minimum 4 GB; Steam median-ish 16 GB). I found no single
  official source saying "laptops typically 8-16 GB"; it is supported by the three above, so mark med and say "साधारण".
- SSD vs HDD: safest simple claim "SSD कित्येक पट वेगवान" (SATA SSD ~5x HDD at 100 MB/s, up to ~50x+ for NVMe Gen5 vs 300 MB/s HDD ceiling is ~50x).
  If a single number is wanted: "SATA SSD ~500 MB/s vs HDD ~100-300 MB/s" (Wikipedia). Do not claim "100x".
- CPU example: "तुमच्या लॅपटॉपमध्ये साधारण ८-१० कोर" is OK (MacBook Air 10; Steam 6-8). GHz: "३ गीगाहर्ट्झ = सेकंदाला ३०० कोटी टिक" (3 billion = 300 crore).
  Indian counting: 1 billion = 100 crore. 3 billion = 300 crore. Check the scriptwriter writes it as "३०० कोटी".
- Core ratio: 21,760 vs 10 = ~2,000x more cores. Say "दोन हजार पट जास्त कोर" only with the caveat that GPU cores are simpler; or say "हजारो".

## 3. Hook angles (Marathi, each <= 12 words)

1. Number: "तुमच्या कॉम्प्युटरमध्ये ३०० कोटी टिक-टिक दर सेकंदाला चालतात!" (3 GHz = 3 billion ticks/s; 10 words)
2. Contradiction: "फोन बंद केला तरी फोटो कसे राहतात, पण ॲप्स जातात?" (storage vs RAM; 10 words). Safer alt: "बंद केल्यावर फाइल राहते, पण उघडी स्क्रीन का जाते?"
3. Direct question: "फोटोवर बोट ठेवल्यावर, आतमध्ये नेमकं काय घडतं?" (9 words)

## 4. Visual ideas per beat

1. Hook: laptop exploded into 6 coloured parts floating; labels pop in. Or a house cutaway with 6 rooms (map).
2. CPU: chef at one stove doing steps with a numbered recipe; counter_stat "३ GHz = ३०० कोटी टिक/से" with a ticking metronome;
   cores = 4/8/10 chefs appearing. Use `counter_stat`.
3. RAM: a table with items; power switch flips off and the table wipes clean (animated sweep). Tag "८-१६ GB".
4. Storage: godown shelves; power-off -> shelves unchanged. Side-by-side SSD (no moving parts, chip grid) vs HDD (spinning disk + arm),
   bar compare ~500 vs ~100-300 MB/s (Wikipedia ranges). Use a comparison template.
5. GPU: one chef vs a grid of 21,760 tiny dots lighting up; screen with pixels coloured in parallel; small AI badge.
6. Motherboard: top-down board with roads (traces) and arrows between parts; PSU: wall socket -> plug -> small steady current; input/output icons
   (keyboard, mouse, touch -> screen, speaker).
7. Walkthrough: one continuous path/timeline highlighting each node in turn: finger tap -> storage (find file) -> RAM (copy to table)
   -> CPU (decode steps) -> GPU (paint pixels) -> screen. Reuse a single "pipeline" diagram, light one node per scene, keep the photo thumbnail travelling.
8. AI: matrix grid of numbers being multiplied by thousands of helpers; recap list of 6 analogies; callback to hook.

## 5. Pitfalls

- **GHz != speed.** Wikipedia: clock rate is only a rough indicator, useful within the same family. Say "टिक", never "जास्त GHz = नेहमी वेगवान".
- **Cores analogy:** "more cores = proportionally faster" is false; many programs use only a few. Do not say chefs "double the speed".
- **RAM vs storage confusion:** common error is calling the SSD "memory". Keep "मेमरी = रॅम (तात्पुरती)" and "स्टोरेज = कायमची". On phones, "128 GB" usually means storage, "8 GB" = RAM.
- **Volatile caveat:** data survives only while powered; do not claim "instantly gone to the byte on button press" - say "वीज गेली की रिकामी".
- **SSD durability:** SSDs do not "never lose data" (unpowered NAND can leak charge over long storage). Do not claim permanence forever; just say "वीज बंद असली तरी डेटा राहतो".
- **GPU "cores" are not CPU "cores".** 21,760 CUDA cores are tiny, simple units; never say a 5090 is "2,000x faster than CPU". Compare the idea, not speed.
- **Integrated GPUs:** many laptops/phones have the GPU inside the same chip (e.g. Apple M-series 8-10 GPU cores); a separate graphics card is only in gaming/creator PCs. Mention once if shown.
- **CPU also does graphics/AI tasks on small jobs;** the GPU is not "only for games". Keep "graphics + AI" but do not say CPU cannot do AI.
- **Walkthrough is simplified:** real OS also uses cache, drivers, decoding hardware (video/image decode can be on the GPU or a media engine), and the screen is driven by the display controller. Label it "सोपं चित्र". Do NOT claim the photo is always decoded on the CPU; say "CPU स्टेप्स ठरवतो".
- **Windows 11 numbers (1 GHz, 4 GB) are minimums,** not typical. Don't present them as "normal laptop".
- **Steam survey is a gamer sample** (Nov 2026), not all PCs. Use only as "सर्वात सामान्य".
- **Apple M5 MacBook Air page** was the current page on 2026-12-10; core/RAM numbers can change with new releases. Attribute: "ॲपलच्या मते".
- Wikipedia is the secondary source for most; for the final video prefer the vendor/Wikipedia pairing shown above. No sources found for "typical laptop RAM" from a dedicated official page (Crucial pages were blocked). Mark med.
- Avoid repeating: SMs, warps, CUDA architecture, fetch-decode pipeline detail, "world's fastest 2026 chips".

## 6. Viral Curiosity and Retention Triggers

**Personal stakes (next 12 months):** Buying/upgrading a laptop or phone: knowing "RAM vs storage" stops people overpaying for the wrong spec
(e.g. paying for 1 TB storage when slowness is due to RAM, or an HDD laptop that is slow vs SSD). Also tells them why a laptop with low RAM
hangs, and why AI features (photo apps, chatbots) need a GPU/NPU-class chip. Directly useful for students buying a first laptop.

**3 thumbnail / OST triggers (<= 4 words):**
1. "३०० कोटी टिक-टिक!"
2. "बंद केलं की गायब!" (RAM forgets)
3. "२१,७६० मदतनीस!"

**3 mid-video re-hooks:**
- ~25% (after CPU): "पण आचारी खूप वेगवान असला तरी... सामान ठेवायला जागा नसेल तर?" -> leads into RAM + storage and the "forgets" twist.
- ~55% (after RAM/storage/GPU): "आता सर्वात मोठा प्रश्न: फोटोवर क्लिक केल्यावर ६ भाग कसे एकमेकांशी बोलतात?" -> start the walkthrough; viewer waits to see the full path.
- ~80% (during walkthrough end): "आणि हीच पद्धत AI ला चालवते - पण CPU नाही, जीपीयू का?" -> final reveal: AI is thousands of identical multiplications.

**Long-form expansion (8-12 min):** "संगणक आतून: एका बटणापासून फोटोपर्यंत" - follow one keypress/photo with real parts shown (opening a PC, motherboard tour),
cache levels (L1/L2/L3), RAM speed DDR4/DDR5, SSD NAND/NVMe vs SATA, integrated vs discrete GPU, how to read a laptop spec sheet and buy wisely
(budget guide in India), and then a separate "GPU vs CPU for AI" video linked to llm-inference-marathi. Series: playlist "संगणक कसा चालतो".

## 7. Open items for the scriptwriter / fact-checker
- No number was verified for "typical Indian laptop"; use "साधारण ८-१६ जीबी" and attribute Apple for 16 GB.
- Add a source in the brief for every number used (https links above). "माहिती डिसेंबर २०२६ पर्यंतची" for Apple/Steam/NVIDIA facts.
- RTX 5090 is shown as an extreme example of GPU core count only; it is a ~$1,999 launch-MSRP US card (Wikipedia), not a typical user's GPU.
