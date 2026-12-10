#!/usr/bin/env bash
# Sets every GitHub Actions secret and variable the daily video workflow needs.
# Run on your Mac from the repo folder:   bash scripts/setup-daily-secrets.sh
# Needs the GitHub CLI (brew install gh) logged in (gh auth login). Values are never printed.
set -euo pipefail

REPO="${REPO:-suryavanshi-cmd/youtube}"
cd "$(dirname "$0")/.."

command -v gh >/dev/null || { echo "Install the GitHub CLI first: brew install gh"; exit 1; }
# `gh auth status` fails if any saved login is stale, so test the repo itself instead.
gh api "repos/$REPO" --jq .full_name >/dev/null 2>&1 || {
  echo "gh can't reach $REPO. Run: gh auth status   (a GH_TOKEN/GITHUB_TOKEN env var can override your login: unset it)"; exit 1; }

put() {  # put NAME  (value on stdin)
  gh secret set "$1" --repo "$REPO" >/dev/null && echo "  ✓ secret $1"
}
ask() {  # ask NAME "prompt" [hidden]
  local v
  if [ "${3:-}" = hidden ]; then read -r -s -p "$2: " v; echo; else read -r -p "$2: " v; fi
  [ -n "$v" ] || { echo "  - skipped $1 (empty)"; return 0; }
  printf '%s' "$v" | put "$1"
}

echo "Setting secrets on $REPO"

# 1. Google Chirp TTS key from .env
if [ -f .env ] && grep -q '^GOOGLE_TTS_API_KEY=' .env; then
  grep '^GOOGLE_TTS_API_KEY=' .env | head -1 | cut -d= -f2- | sed -e 's/^["'\'']//' -e 's/["'\'']$//' | tr -d '\r\n' | put GOOGLE_TTS_API_KEY
else
  ask GOOGLE_TTS_API_KEY "Google TTS API key" hidden
fi

# 2. YouTube token (Marathi Sense) from token.json
if [ -f token.json ]; then put YOUTUBE_TOKEN_JSON < token.json; else echo "  - token.json not found, skipped YOUTUBE_TOKEN_JSON"; fi

# 3. Claude token for script writing
echo
echo "Claude token: in another Terminal run  claude setup-token  and paste the token it prints."
ask CLAUDE_CODE_OAUTH_TOKEN "Claude token (sk-ant-oat...)" hidden

# 4. Cloudflare R2 (dashboard -> R2 -> Manage API tokens -> Object Read & Write on your bucket)
echo
echo "Cloudflare R2: Account ID is on the R2 overview page; create the bucket and an API token first."
ask MX_R2_ACCOUNT_ID "R2 Account ID"
ask MX_R2_BUCKET "R2 bucket name (e.g. marathi-sense-videos)"
ask MX_R2_ACCESS_KEY_ID "R2 Access Key ID"
ask MX_R2_SECRET_ACCESS_KEY "R2 Secret Access Key" hidden

# 5. Variables: standing yes for rights + AI-voice flags, private YouTube uploads on
gh variable set AUTO_FLAGS --repo "$REPO" --body yes >/dev/null && echo "  ✓ variable AUTO_FLAGS=yes"
gh variable set YOUTUBE_AUTO_UPLOAD --repo "$REPO" --body true >/dev/null && echo "  ✓ variable YOUTUBE_AUTO_UPLOAD=true"

echo
echo "Now set on $REPO:"
gh secret list --repo "$REPO" | cut -f1
gh variable list --repo "$REPO"
