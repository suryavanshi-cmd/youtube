"""Google Colab GPU Forced-Aligner & Blender Cycles OptiX Helper.

Run inside a Google Colab L4 / A100 / T4 runtime to provide:
1. Exact millisecond Marathi/Hindi/English forced word alignment (/align endpoint)
   compatible with `MX_ALIGNER_URL` in `explainer/tts.py` (uses `ctc-forced-aligner`
   or `whisperx` on GPU).
2. Accelerated Blender Cycles OPTIX / CUDA scene rendering helper (`render_blender_gpu`).

Usage in Colab cell:
    !pip install -q fastapi uvicorn ctc-forced-aligner pyngrok torch torchaudio
    !python workers/colab_gpu_worker.py --port 8787
"""
from __future__ import annotations

import argparse
import base64
import os
import subprocess
import tempfile
from pathlib import Path


def align_audio_ctc(wav_path: Path, text: str, language: str = "mr", device: str = "cuda") -> list[dict]:
    """Forced-align exact transcript words to audio waveform using CTC alignment."""
    from ctc_forced_aligner import (
        generate_emissions,
        get_alignments,
        get_spans,
        load_alignment_model,
        load_audio,
        postprocess_results,
        preprocess_text,
    )
    import torch

    lang_iso = {"mr": "mar", "hi": "hin", "en": "eng"}.get(language, "mar")
    dtype = torch.float16 if device == "cuda" else torch.float32
    model, tokenizer = load_alignment_model(device, dtype=dtype)
    waveform = load_audio(str(wav_path), model.dtype, model.device)
    emissions, stride = generate_emissions(model, waveform, batch_size=8)
    tokens_starred, text_starred = preprocess_text(text, romanize=True, language=lang_iso)
    segments, scores, blank_token = get_alignments(emissions, tokens_starred, tokenizer)
    spans = get_spans(tokens_starred, segments, blank_token)
    word_timestamps = postprocess_results(text_starred, spans, stride, scores)
    return [
        {"text": w["text"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)}
        for w in word_timestamps
    ]


def serve_aligner(host: str = "0.0.0.0", port: int = 8787) -> None:
    """Launch FastAPI forced-aligner HTTP server for `MX_ALIGNER_URL=http://<url>/align`."""
    from fastapi import FastAPI
    from pydantic import BaseModel
    import torch
    import uvicorn

    app = FastAPI(title="Marathi Forced Aligner (Colab GPU)")
    device = "cuda" if torch.cuda.is_available() else "cpu"

    class AlignReq(BaseModel):
        audio_base64: str
        text: str
        language: str = "mr"

    @app.get("/health")
    def health():
        return {"ok": True, "device": device}

    @app.post("/align")
    def align(req: AlignReq):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            tf.write(base64.b64decode(req.audio_base64))
            wav = Path(tf.name)
        try:
            words = align_audio_ctc(wav, req.text, req.language, device=device)
            return {"words": words, "device": device}
        finally:
            wav.unlink(missing_ok=True)

    uvicorn.run(app, host=host, port=port)


def render_blender_gpu(job_json: Path, blender_exe: str = "blender") -> None:
    """Run Blender Cycles GPU (OPTIX/CUDA) on a `explainer/blender/render_scene.py` job."""
    env = dict(os.environ)
    env.setdefault("MX_BLENDER_ENGINE", "CYCLES")
    subprocess.run(
        [blender_exe, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1",
         "-P", "explainer/blender/render_scene.py", "--", str(job_json)],
        env=env,
        check=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8787)
    args = p.parse_args()
    serve_aligner(args.host, args.port)
