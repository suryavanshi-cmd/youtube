#!/usr/bin/env bash
# PreToolUse(Bash): block public publishing and secret leaks unless the user explicitly approved.
# Exit 2 = block the tool call; stderr is shown to Claude as the reason.
cmd="$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)"

if echo "$cmd" | grep -Eq 'upload\.py'; then
  if echo "$cmd" | grep -Eq -- '--privacy[ =](public|unlisted)|--publish-at|--approve-publish'; then
    if [ "${YT_PUBLISH_APPROVED:-}" != "1" ]; then
      echo "Blocked: public/scheduled publishing needs the user's explicit approval. Upload as private, or ask the user; they can set YT_PUBLISH_APPROVED=1 for this run." >&2
      exit 2
    fi
  fi
fi

if CMD="$cmd" python3 -c 'import os,re,sys; c=os.environ["CMD"]; sys.exit(0 if re.search(r"git\s+(add|commit)\b[^|;&]*?(?:^|[\s/])(\.env(?!\.example)(?:\.\S+)?|client_secrets?\S*\.json|token\S*\.json)(?:\s|$)", c) else 1)'; then
  echo "Blocked: never commit secrets (.env, client_secret*.json, token*.json)." >&2
  exit 2
fi
exit 0
