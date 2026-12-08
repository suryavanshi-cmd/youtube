---
paths:
  - "explainer/**/*.py"
  - "factory/**/*.py"
  - "tests/**/*.py"
---
# Python pipeline code

- Python 3.11+, type hints, stdlib first; current deps: pydantic, numpy, pillow, playwright, edge-tts, fonttools.
- External tools via `subprocess.run([...], check=True)` (never `shell=True`); ffmpeg/ffprobe must exist.
- Network calls (TTS) use `urllib` with timeouts and clear `RuntimeError` messages naming the env var needed.
- Every step must be idempotent and cache by content (see `tts.py` cache.json).
- Add/adjust tests in `tests/test_explainer.py`; run `python -m unittest discover -s tests` before committing.
- Algorithms are documented in `docs/ALGORITHMS.md` — update it when you change one.
