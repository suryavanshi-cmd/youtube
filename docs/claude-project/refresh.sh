#!/bin/bash
# Copy the repo's current rule/docs files into the Claude Project pack (run from anywhere).
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; K="$ROOT/docs/claude-project/knowledge"
cp "$ROOT/AGENTS.md" "$K/10-repo-AGENTS.md"
cp "$ROOT/CLAUDE.md" "$K/11-repo-CLAUDE.md"
[ -f "$ROOT/docs/STRATEGY.md" ] && cp "$ROOT/docs/STRATEGY.md" "$K/12-STRATEGY.md"
[ -f "$ROOT/docs/ALGORITHMS.md" ] && cp "$ROOT/docs/ALGORITHMS.md" "$K/13-ALGORITHMS.md"
[ -f "$ROOT/docs/DASHBOARD.md" ] && cp "$ROOT/docs/DASHBOARD.md" "$K/14-DASHBOARD.md"
[ -f "$ROOT/docs/SERIES-zero-to-ai.md" ] && cp "$ROOT/docs/SERIES-zero-to-ai.md" "$K/15-SERIES-zero-to-ai.md"
python3 - "$ROOT" "$K/08-file-tree.md" <<'PY'
import os, sys
root, out = sys.argv[1], sys.argv[2]
skip = {".git", ".venv", "__pycache__", "build", "videos", "library", "logs", "secrets", "node_modules", "assets"}
lines = ["# 08 Repo file tree (generated)", "", "```"]
for d, dirs, files in os.walk(root):
    dirs[:] = sorted(x for x in dirs if x not in skip and not x.startswith(".") or x in (".claude", ".github"))
    rel = os.path.relpath(d, root); depth = 0 if rel == "." else rel.count(os.sep) + 1
    if depth > 3: dirs[:] = []; continue
    if rel != ".": lines.append("  " * (depth - 1) + os.path.basename(d) + "/")
    for f in sorted(files):
        if f.startswith(".env") or f.startswith("token") or f.startswith("client_secret") or f.endswith((".pyc", ".mp4")): continue
        lines.append("  " * depth + f)
lines.append("```")
open(out, "w").write("\n".join(lines[:900]) + "\n")
PY
echo "pack refreshed: $K"
