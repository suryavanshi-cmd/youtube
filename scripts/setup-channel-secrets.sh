#!/usr/bin/env bash
# Save one channel's YouTube and Instagram tokens as GitHub Actions secrets. Values are never printed.
# Run on your Mac from the repo folder:   bash scripts/setup-channel-secrets.sh <channel_id>
# Opens a Google sign-in: pick the account or brand channel that owns this channel.
set -euo pipefail
REPO="${REPO:-suryavanshi-cmd/youtube}"
cd "$(dirname "$0")/.."
PY="${MX_PYTHON:-.venv/bin/python}"; [ -x "$PY" ] || PY=python3
ID="${1:-}"
"$PY" - "$ID" <<'PYEOF' || exit 1
import sys
from factory.tokens import load_channels
ids = [c["id"] for c in load_channels()]
if sys.argv[1] not in ids:
    sys.exit("Usage: bash scripts/setup-channel-secrets.sh <channel_id>\nChannels: " + ", ".join(ids))
PYEOF
gh api "repos/$REPO" --jq .full_name >/dev/null || { echo "gh can't reach $REPO. Run: gh auth login"; exit 1; }
PREFIX="$(printf '%s' "$ID" | tr '[:lower:]' '[:upper:]')"
put() { gh secret set "$1" --repo "$REPO" >/dev/null && echo "  saved $1"; }

read -r -p "Sign in to YouTube for $ID now? [Y/n] " yn
if [[ ! "$yn" =~ ^[Nn] ]]; then
  if [ "$ID" = marathi_sense ]; then
    "$PY" upload.py --authorize
    put YOUTUBE_TOKEN_JSON < token.json
  else
    "$PY" upload.py --authorize --channel "$ID"
    put "${PREFIX}_YOUTUBE_TOKEN_JSON" < "secrets/youtube/$ID.json"
  fi
fi

read -r -s -p "Instagram access token for $ID (hidden, Enter to skip): " ig_token; echo
if [ -n "$ig_token" ]; then
  printf '%s' "$ig_token" | put "${PREFIX}_IG_ACCESS_TOKEN"
  if [[ "$ig_token" != IG* ]]; then
    read -r -p "This is a Facebook Login token. Instagram user id: " ig_user
    printf '%s' "$ig_user" | put "${PREFIX}_IG_USER_ID"
  fi
fi
echo "Check it: GitHub > Actions > Channel token health > Run workflow"
