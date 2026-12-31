#!/usr/bin/env bash
# Pro FFmpeg color grading, 35mm film grain, vignette, and LUFS loudness verification
# Usage: ./studio/scripts/ffmpeg_pro_edit.sh input.mp4 output_pro.mp4 [good_teacher_cinematic|good_teacher_museum_warm|arcane_dramatic]
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4> [preset]" >&2
  exit 2
fi

SRC="$1"
DST="$2"
PRESET="${3:-good_teacher_cinematic}"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if [[ -x ".venv/bin/python" ]]; then
  PYTHON_BIN=".venv/bin/python"
fi

"$PYTHON_BIN" -m explainer.pro_edit polish "$SRC" "$DST" --preset "$PRESET"

echo "--- Loudness verification (target: -14 +/- 2 LUFS) ---"
ffmpeg -hide_banner -i "$DST" -af "ebur128=framelog=quiet" -f null - 2>&1 | grep -E "I:|Peak:" | tail -n 5 || true
