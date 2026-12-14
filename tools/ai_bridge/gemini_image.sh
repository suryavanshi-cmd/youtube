#!/usr/bin/env bash
# Generate one image with Google Antigravity's built-in image model (Gemini / Nano Banana),
# using the owner's signed-in Antigravity account (subscription quota, not a paid API key).
#
# Usage: tools/ai_bridge/gemini_image.sh <out.png> "<prompt>" [aspect]
#   aspect defaults to 9:16 (Shorts). Example:
#   tools/ai_bridge/gemini_image.sh explainers/my-id/assets/s03_battery.png "glowing phone battery at 80% on a dark desk"
#
# Notes
# - Needs the Antigravity CLI (`agy`, installed by the Antigravity app at ~/.gemini/bin/agy) and `agy login`.
# - Runs in --mode auto (no --dangerously-skip-permissions). Check quota with: ~/.gemini/bin/agy usage
# - Keep Marathi text OUT of generated images (models misspell Devanagari). Put text in captions / ost instead.
# - Generated images are AI-made: tick YouTube's altered/synthetic-content disclosure when they show realistic scenes.
set -euo pipefail

AGY="${AGY:-$HOME/.gemini/bin/agy}"
out="${1:?usage: gemini_image.sh <out.png> \"<prompt>\" [aspect]}"
prompt="${2:?missing prompt}"
aspect="${3:-9:16}"

[ -x "$AGY" ] || { echo "agy not found at $AGY (open Antigravity once, or set AGY=...)" >&2; exit 2; }
mkdir -p "$(dirname "$out")"
out_abs="$(cd "$(dirname "$out")" && pwd)/$(basename "$out")"
log="${out_abs%.*}.agy.jsonl"

"$AGY" --mode auto --output-format stream-json --print-timeout 600s -p \
"Generate exactly ONE image with your built-in image generation tool (a real generated image, never code, SVG or a placeholder).
Aspect ratio: ${aspect}. No text, letters, logos or watermarks in the image.
Subject: ${prompt}
Save it as a PNG at: ${out_abs}
Do not create or change any other file. Reply with only the saved path." > "$log"

if [ ! -s "$out_abs" ]; then
  echo "No image written to $out_abs. Agent log: $log" >&2
  exit 1
fi
echo "$out_abs"
