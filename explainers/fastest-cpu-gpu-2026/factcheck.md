# Fact-check: fastest-cpu-gpu-2026

Checked 2026-12-10 against the brief's cited sources and independent hardware specifications.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Switch | Modern chips pack billions of transistors switching 1/0 | ✅ | RTX 5090 GB202 has 92.2B transistors; Rubin has 336B transistors (`https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review`) | none |
| Clock | Chip clock ticks 5.4 billion times/sec (540 crore/sec) | ✅ | 5.4 GHz max boost clock = 5.4 × 10⁹ cycles/sec, matching Threadripper PRO 9995WX boost (`https://www.amd.com/en/blogs/2025/amd-introduces-new-zen-5-based-ryzen-threadripper-pro.html`) | none |
| CPUKitchen / GPUKitchen / Cache / CoreSteps | CPU = few smart chefs; GPU = thousands of parallel helpers; Cache→RAM→SSD hierarchy; Fetch-Decode-Execute-Store | ✅ | Standard computer architecture concepts and analogies | none |
| Threadripper | AMD Threadripper PRO 9995WX: 96 cores, 192 threads, 5.4 GHz boost, 350 W TDP, "top desktop CPU" | ⚠️ | 96C / 192T / 5.4 GHz / 350 W confirmed (`https://www.amd.com/en/blogs/2025/amd-introduces-new-zen-5-based-ryzen-threadripper-pro.html`). Minor framing note: strictly HEDT/workstation desktop class (server EPYC parts scale higher) | Optional: "डेस्कटॉप/वर्कस्टेशन सीपीयू" |
| Apple | Apple M5 Ultra (Aug 2026): 36 CPU cores, 80 GPU cores, 512 GB unified memory, 1.2 TB/s bandwidth; "Apple says one core is fastest" | ✅ | Top-tier M5 Ultra specs (36-core CPU with 12 super cores, 80-core GPU, up to 512 GB, 1.2 TB/s) and Apple's "world's fastest CPU core" claim properly attributed (`https://www.apple.com/newsroom/2026/08/apple-introduces-m6-and-m5-ultra-for-a-big-leap-in-performance-and-ai-compute/`, `https://www.macrumors.com/2026/08/25/apple-debuts-m5-ultra/`) | none |
| RTX5090 | NVIDIA RTX 5090: 21,760 CUDA cores, 32 GB memory, 1,792 GB/s bandwidth, 92B transistors | ✅ | 21,760 CUDA cores, 32 GB GDDR7, 1,792 GB/s, 92.2B transistors (`https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/`, `https://www.techpowerup.com/gpu-specs/geforce-rtx-5090.c4216`) | none |
| GPUInside | 170 SMs × 128 cores inside RTX 5090 | ✅ | 170 active SMs × 128 FP32 CUDA cores/SM = 21,760 cores (`https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/`) | none |
| Triangles | Game frames built from triangles filled pixel by pixel | ✅ | Standard triangle rasterization pipeline | none |
| Rubin | NVIDIA Rubin: 336B transistors, 288 GB HBM4, ~20 TB/s bandwidth, shipping Aug 2026 | ⚠️ | 336B transistors, 288 GB HBM4, and Aug 2026 shipments confirmed; official peak bandwidth reaches up to 22 TB/s, so `~20 TB/s` is a conservative approximation (`https://gpuperhour.com/blog/nvidia-vera-rubin`, `https://www.techtimes.com/articles/319203/20260627/nvidia-vera-rubin-ships-this-fall-8-cloud-partners-10x-lower-token-cost-hbm4-triples-bandwidth.htm`) | Optional: `~22 TB/s` (current `~20 TB/s` is honestly marked `~`) |
| Highway | PC RAM ~90 GB/s vs Rubin ~20,000 GB/s (>200× wider) | ✅ | Dual-channel DDR5-5600/6000 theoretical peak ~89.6–96 GB/s vs 20,000–22,000 GB/s HBM4 (>220×) | none |
| CoreCompare | Threadripper 96 vs M5 Ultra 36 vs RTX 5090 21,760 cores | ✅ | Matches verified counts in scenes 8–10 | none |
| Next | 2027 rumours: Intel Nova Lake, AMD Zen 6, NVIDIA Rubin Ultra | ✅ | Properly labelled "बातम्यांनुसार" (rumoured/reported) for Q1 2027 Nova Lake, post-Computex 2027 Zen 6, and 2027 Rubin Ultra (`https://wccftech.com/intel-nova-lake-core-ultra-400-q1-2027-launch-lga-1954-razor-lake-hammer-lake-desktop-cpus/`, `https://videocardz.com/newz/amd-zen-6-desktop-ryzen-cpus-reportedly-delayed-until-after-computex-2027`) | none |

Verdict: PASS (0 ❌, 2 ⚠️). Conservative `~20 TB/s` and "डेस्कटॉप" shorthand are acceptable for a beginner explainer; ready for build.
