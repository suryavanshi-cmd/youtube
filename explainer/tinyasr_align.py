"""TelegramMessenger/TinyASR local word-level alignment & voice-first ASR bridge.

Upstream references:
  - Core Rust/C-API engine: https://github.com/dkaraush/tinyasr
  - Quantized INT4 Zipformer checkpoints (75 languages, ~30-38 MiB each):
      https://huggingface.co/TelegramMessenger/TinyASR
    * English: `en`
    * Hindi / Marathi / Urdu shared Devanagari checkpoint: `hi-mr-ur`

Why TinyASR matters in this studio:
  1. Solves word-level timing for TTS providers that don't emit word boundaries
     (Sarvam Bulbul, Google Chirp 3 HD, own recordings) locally on CPU with
     ~100 MiB RAM and zero GPU.
  2. Drives exact karaoke captions, SFX cue impacts, and 3D character lip-sync
     visemes (both Three.js `three_good_teacher` and Blender `gt_mentor_stage`).
  3. Powers xQcow1-style voice-first dictation ("Talk first, clean up second"):
     speak an episode idea into a WAV/MP3 -> TinyASR transcribes locally ->
     `studio/orchestrator.py` translates it into a strict Anchor+Delta brief.

Integration order in `explainer/tts.py::forced_align`:
  - Set `MX_ALIGNER=tinyasr` (or auto-detect when `tinyasr`/`tinyasr-kit` is installed
    and `MX_ALIGNER` is not set to `http`/`off`).
  - Falls back cleanly to `MX_ALIGNER_URL` (remote WhisperX) or deterministic
    grapheme estimation when TinyASR is not installed yet.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

TINYASR_REPO = "https://github.com/dkaraush/tinyasr"
TINYASR_HF = "https://huggingface.co/TelegramMessenger/TinyASR"
TINYASR_PIP_INSTALL = "pip install --only-binary=:all: tinyasr"
TINYASR_UV_INSTALL = "uv tool install --python 3.12 --no-build tinyasr"

# Model pack mapping on HuggingFace TelegramMessenger/TinyASR (exact `tinyasr` CLI model IDs)
LANG_TO_MODEL = {
    "en": "en-es-it-pt",
    "en-in": "en-es-it-pt",
    "en-us": "en-es-it-pt",
    "hi": "hi-mr-ur",
    "hi-in": "hi-mr-ur",
    "mr": "hi-mr-ur",
    "mr-in": "hi-mr-ur",
    "ur": "hi-mr-ur",
}


def model_for_language(lang: str) -> str:
    """Resolve brief language code ('en', 'hi', 'mr') to TinyASR checkpoint id."""
    return LANG_TO_MODEL.get((lang or "en").strip().lower(), "en-es-it-pt")


def _python_backend() -> tuple[str | None, Any]:
    for mod_name in ("tinyasr", "tinyasr_kit"):
        try:
            return mod_name, importlib.import_module(mod_name)
        except Exception:  # noqa: BLE001
            continue
    return None, None


def _cli_backend() -> str | None:
    candidates = [
        os.environ.get("MX_TINYASR_BIN", "").strip(),
        shutil.which("tinyasr") or "",
        str(Path.home() / ".local" / "bin" / "tinyasr"),
        shutil.which("tinyasr-kit") or "",
        str(Path.home() / ".local" / "bin" / "tinyasr-kit"),
    ]
    for exe in candidates:
        if exe and Path(exe).is_file() and os.access(exe, os.X_OK):
            return exe
    return None


def status() -> dict[str, Any]:
    """Inspect local TinyASR Python / CLI availability."""
    py_name, _ = _python_backend()
    cli = _cli_backend()
    return {
        "available": bool(py_name or cli),
        "python_package": py_name,
        "cli_binary": cli,
        "repo": TINYASR_REPO,
        "huggingface_models": TINYASR_HF,
        "language_models": {"en": "en-es-it-pt", "hi": "hi-mr-ur", "mr": "hi-mr-ur"},
        "install_pip": TINYASR_PIP_INSTALL,
        "install_uv": TINYASR_UV_INSTALL,
    }


def _normalize_words(raw_result: Any) -> list[dict[str, Any]]:
    """Normalize outputs from `tinyasr`, `tinyasr-kit`, or CLI JSON into canonical word dicts."""
    words_in: list[Any] = []
    if isinstance(raw_result, dict):
        if raw_result.get("words"):
            words_in = list(raw_result["words"])
        elif raw_result.get("pieces"):
            for piece in raw_result["pieces"]:
                words_in.extend(piece.get("words") or [])
        elif raw_result.get("segments"):
            for seg in raw_result["segments"]:
                words_in.extend(seg.get("words") or [])
    elif hasattr(raw_result, "words") and raw_result.words:
        words_in = list(raw_result.words)
    elif hasattr(raw_result, "pieces") and raw_result.pieces:
        for piece in raw_result.pieces:
            words_in.extend(getattr(piece, "words", None) or [])
    elif hasattr(raw_result, "segments") and raw_result.segments:
        for seg in raw_result.segments:
            words_in.extend(getattr(seg, "words", None) or [])

    out: list[dict[str, Any]] = []
    for item in words_in:
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("word") or "").strip()
            start = item.get("start")
            end = item.get("end")
            conf = item.get("confidence", item.get("prob", 1.0))
        else:
            text = str(getattr(item, "text", None) or getattr(item, "word", "")).strip()
            start = getattr(item, "start", None)
            end = getattr(item, "end", None)
            conf = getattr(item, "confidence", 1.0)
        if not text or start is None or end is None:
            continue
        st = max(0.0, float(start))
        en = max(st + 0.01, float(end))
        out.append({"text": text, "start": round(st, 3), "end": round(en, 3), "confidence": round(float(conf), 3)})
    return out


def transcribe_with_timestamps(
    audio_path: Path,
    *,
    lang: str = "en",
    threads: int | None = None,
) -> dict[str, Any]:
    """Transcribe an audio file using local TinyASR and return text + word-level timestamps.

    Returns {"ok": bool, "backend": str, "model": str, "text": str, "words": list[dict]}.
    """
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    model_id = os.environ.get("MX_TINYASR_MODEL", "").strip() or model_for_language(lang)
    n_threads = threads or int(os.environ.get("MX_TINYASR_THREADS", "2"))

    py_name, mod = _python_backend()
    if mod is not None:
        if hasattr(mod, "Model"):
            mdl = mod.Model(model_id, threads=n_threads)
            raw = mdl.transcribe(str(audio_path), language=lang)
        elif hasattr(mod, "transcribe"):
            raw = mod.transcribe(str(audio_path), language=lang)
        else:
            raise RuntimeError(f"Unsupported {py_name} module API")
        words = _normalize_words(raw)
        if isinstance(raw, dict):
            text = str(raw.get("text") or " ".join(w["text"] for w in words)).strip()
        else:
            text = str(getattr(raw, "text", None) or " ".join(w["text"] for w in words)).strip()
        return {"ok": True, "backend": f"python:{py_name}", "model": model_id, "text": text, "words": words}

    cli = _cli_backend()
    if cli:
        short_lang = (lang or "en").strip().lower().split("-")[0]
        cmd = [cli, "transcribe", "--model", model_id, "--language", short_lang, "--threads", str(n_threads), "--json", str(audio_path)]
        if Path(cli).name == "tinyasr-kit":
            cmd = [cli, "transcribe", str(audio_path), "--timestamps", "--output", "json"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"TinyASR CLI failed: {res.stderr.strip()}")
        raw = json.loads(res.stdout)
        words = _normalize_words(raw)
        text = str(raw.get("text") or " ".join(w["text"] for w in words)).strip() if isinstance(raw, dict) else " ".join(w["text"] for w in words)
        return {"ok": True, "backend": f"cli:{Path(cli).name}", "model": model_id, "text": text, "words": words}

    return {
        "ok": False,
        "backend": "unavailable",
        "model": model_id,
        "text": "",
        "words": [],
        "hint": f"Install TelegramMessenger/TinyASR locally: {TINYASR_PIP_INSTALL}",
    }


def align_wav(wav: Path, spoken_text: str, lang: str = "en") -> list[dict[str, Any]]:
    """Drop-in local word aligner for `explainer/tts.py::forced_align`.

    Returns [] cleanly if TinyASR is not installed so `tts.py` can fall back to
    `MX_ALIGNER_URL` or deterministic estimation.
    """
    _ = spoken_text  # TinyASR decodes directly; tts.py::map_spoken_to_display aligns to display text
    if not status()["available"]:
        return []
    rep = transcribe_with_timestamps(wav, lang=lang)
    return rep.get("words") or []


def words_to_visemes(words: list[dict[str, Any]], fps: int = 30) -> list[dict[str, Any]]:
    """Map word timestamps to stylized 3D character mouth viseme tracks (A/E/O/M/REST).

    Shared by Three.js (`three_good_teacher`) and Blender (`gt_mentor_stage`) rigs.
    """
    track: list[dict[str, Any]] = []
    for w in words:
        txt = re.sub(r"[^a-zA-Z0-9\u0900-\u097f]", "", str(w.get("text", ""))).lower()
        st = float(w["start"])
        en = float(w["end"])
        dur = max(0.04, en - st)
        if not txt:
            continue
        # Deterministic phonetic bucket sequence for expressive lip movement
        n_syll = max(1, min(4, len(txt) // 2))
        step = dur / n_syll
        for k in range(n_syll):
            ch = txt[min(len(txt) - 1, k * max(1, len(txt) // n_syll))]
            if ch in "mbpमबप":
                vis = "M"
            elif ch in "ouओऊउ":
                vis = "O"
            elif ch in "eiइईएऐ":
                vis = "E"
            else:
                vis = "A"
            t0 = round(st + k * step, 3)
            t1 = round(st + (k + 1) * step, 3)
            track.append({"viseme": vis, "start": t0, "end": t1, "frame": round(t0 * fps)})
    return track


# Needed by words_to_visemes
import re  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="TelegramMessenger/TinyASR alignment & dictation CLI.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="Check local TinyASR availability")
    p_tr = sub.add_parser("transcribe", help="Transcribe audio with word timestamps")
    p_tr.add_argument("audio", type=Path)
    p_tr.add_argument("--lang", default="en")
    p_tr.add_argument("--visemes", action="store_true", help="Also output 3D lip-sync viseme track")

    args = ap.parse_args(argv)
    if args.cmd == "check":
        print(json.dumps(status(), indent=2))
        return 0
    if args.cmd == "transcribe":
        rep = transcribe_with_timestamps(args.audio, lang=args.lang)
        if args.visemes and rep.get("words"):
            rep["visemes"] = words_to_visemes(rep["words"])
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if rep["ok"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
