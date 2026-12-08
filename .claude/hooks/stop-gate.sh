#!/usr/bin/env bash
# Stop hook: before Claude finishes, run the test suite if code, tests, briefs or Claude config changed.
# Exit 2 sends Claude back to work with stderr as the reason (Claude Code allows the stop after repeated blocks).
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
changed="$(git status --porcelain 2>/dev/null | awk '{print $NF}' | grep -E '^(explainer/|tests/|explainers/.*/brief\.json|factory/|\.claude/)' || true)"
[ -z "$changed" ] && exit 0
py=python3; [ -x .venv/bin/python ] && py=.venv/bin/python
out="$($py -m unittest discover -s tests -q 2>&1)" && exit 0
{ echo "Tests fail after your changes. Fix them (don't skip or weaken tests):"; echo "$out" | tail -25; } >&2
exit 2
