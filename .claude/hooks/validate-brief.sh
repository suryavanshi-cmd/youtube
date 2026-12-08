#!/usr/bin/env bash
# PostToolUse(Edit|Write): re-validate an explainer brief right after Claude edits it.
# Exit 2 on PostToolUse shows stderr to Claude so it fixes the brief immediately.
f="$(python3 -c 'import json,sys; d=json.load(sys.stdin).get("tool_input",{}); print(d.get("file_path") or d.get("path") or "")' 2>/dev/null)"
case "$f" in
  */explainers/*/brief.json|explainers/*/brief.json) ;;
  *) exit 0 ;;
esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
out="$(python3 -m explainer validate "$f" 2>&1)" || { echo "brief.json is invalid — fix it:" >&2; echo "$out" >&2; exit 2; }
exit 0
