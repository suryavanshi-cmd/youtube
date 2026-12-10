# Colab GPU / TPU Acceleration Workers

## 1. Exact Marathi Forced Alignment (`MX_ALIGNER_URL`)
Sarvam AI Bulbul v3 and Google Chirp 3 HD deliver realistic Marathi prosody without word timestamps.
Run `colab_gpu_worker.py` on a Google Colab **L4 / T4 / A100** GPU (free or Pro) and point `MX_ALIGNER_URL` at the `/align` endpoint so `python -m explainer voice explainers/<id>` records exact millisecond word timestamps (`timing_source: "forced_aligned"`).

### Quick Start in Colab (GPU)
```bash
!pip install -q fastapi uvicorn ctc-forced-aligner torch torchaudio
!python workers/colab_gpu_worker.py --port 8787
```
Expose port `8787` (e.g., via Cloudflare Tunnel or ngrok), then on your Mac:
```bash
export MX_ALIGNER_URL="https://<your-tunnel-url>/align"
python -m explainer voice explainers/fastest-cpu-gpu-2026
```

## 2. Blender Cycles GPU Rendering
In Colab with an L4/A100 GPU, set `MX_BLENDER_ENGINE=CYCLES` to accelerate `explainer/blender/templates/*.py` by 10–30× compared to Mac CPU/EEVEE.

## 3. Colab TPU (v5e / v2-8) Dedup, Hook Bandit & Retention Scoring
Run `workers/colab_tpu_worker.py` on Colab TPU (JAX/XLA) or locally (NumPy fallback) for:
- **10-Channel Semantic Deduplication:** `is_topic_unique(candidate, history)` checks cosine similarity `< 0.82` over character 3-gram embeddings (`mr`/`hi`/`en`).
- **Thompson-Sampling Hook Bandit:** `select_hook_archetype(stats)` balances hook exploration vs. exploitation using 48h analytics wins/losses.
- **Retention Risk Scorer:** `score_script_retention(scenes)` flags long hooks, flat sentence rhythm, or missing open loops before rendering.
