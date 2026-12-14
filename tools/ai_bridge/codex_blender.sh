#!/usr/bin/env bash
# Hand a Blender job to OpenAI Codex, which drives the owner's running Blender app through the
# rust-blender-mcp server (registered in ~/.codex/config.toml as `blender`).
#
# Usage: tools/ai_bridge/codex_blender.sh <job.md>
#   <job.md> is a scene request written from codex/BLENDER_INSTRUCTIONS.md (template at the bottom of it).
#
# Before running: open Blender (~/Applications/Blender.app) so Codex edits the scene you can see.
#   Health check: BLENDER_PATH=~/Applications/Blender.app/Contents/MacOS/Blender ~/.local/bin/rust-blender-mcp doctor
# Codex uses the owner's ChatGPT sign-in (`codex login status`). It writes a log next to the job file.
set -euo pipefail

CODEX="${CODEX:-$(command -v codex || echo /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex)}"
job="${1:?usage: codex_blender.sh <job.md>}"
[ -f "$job" ] || { echo "job file not found: $job" >&2; exit 2; }
repo="$(cd "$(dirname "$0")/../.." && pwd)"
rules="$repo/codex/BLENDER_INSTRUCTIONS.md"
log="${job%.*}.codex.log"

cd "$repo"
"$CODEX" exec --skip-git-repo-check -C "$repo" \
"$(cat "$rules")

---------------- JOB ----------------
$(cat "$job")" </dev/null 2>&1 | tee "$log"   # </dev/null: codex exec otherwise waits on stdin
