#!/bin/bash
# Run the video factory once on this Mac. launchd calls it daily (deploy/macos/install-factory.sh);
# factory.cloud_scheduler decides whether today builds a lesson, a Short or nothing (cadence in factory/schedule.json).
#
# - Works in its own git worktree, so the shared ~/youtube-automation checkout is never switched or reset.
# - Keys come from ~/youtube-automation/.env (sourced, never printed); YouTube uploads stay PRIVATE.
# - When factory/schedule.json has nothing left, your local `claude` login writes the next series episode
#   (series-episode skill, fact-check gated) before the build.
# - Records the ledger / schedule / new brief with a commit to main, like the cloud bot did.
set -uo pipefail
MAIN="${MX_MAIN_REPO:-$HOME/youtube-automation}"
WT="${MX_FACTORY_WORKTREE:-$HOME/youtube-factory-runner}"
REF="${MX_FACTORY_REF:-main}"
PY="${MX_PYTHON:-$MAIN/.venv/bin/python}"
CLAUDE_BIN="${MX_CLAUDE_BIN:-$(command -v claude || echo "$HOME/.local/bin/claude")}"
LOCK="${TMPDIR:-/tmp}/mx-local-factory.lock"
mkdir -p "$MAIN/logs"
exec >>"$MAIN/logs/factory-$(date +%Y-%m).log" 2>&1
echo "=== $(date '+%Y-%m-%d %H:%M:%S %Z') local factory run"

mkdir "$LOCK" 2>/dev/null || { echo "previous run still going; skipping"; exit 0; }
trap 'rmdir "$LOCK"' EXIT
[[ -x "$PY" ]] || { echo "missing $PY (python3 -m venv .venv && pip install -r requirements.txt -r explainer/requirements.txt)"; exit 1; }

# 1. Own worktree at the latest $REF, keeping any of our commits that did not get pushed last time.
git -C "$MAIN" fetch -q origin "$REF" || { echo "git fetch failed (offline?)"; exit 1; }
if [[ ! -e "$WT/.git" ]]; then git -C "$MAIN" worktree add -q --detach "$WT" "origin/$REF" || exit 1; fi
cd "$WT" || exit 1
git rebase -q "origin/$REF" || { git rebase --abort; echo "rebase conflict in $WT; fix by hand"; exit 1; }
for f in .env token.json; do [[ -e "$MAIN/$f" && ! -e "$WT/$f" ]] && ln -s "$MAIN/$f" "$WT/$f"; done
for f in "$MAIN"/token_*.json; do [[ -e "$f" && ! -e "$WT/$(basename "$f")" ]] && ln -s "$f" "$WT/"; done
# Per-channel YouTube OAuth (secrets/youtube/<channel>.json, e.g. Fakt 60 Seconds) lives only in the main checkout.
[[ -d "$MAIN/secrets" && ! -e "$WT/secrets" ]] && ln -s "$MAIN/secrets" "$WT/secrets"
if [[ -f "$MAIN/.env" ]]; then set -a; . "$MAIN/.env"; set +a; fi
export PYTHONUNBUFFERED=1

# 2. Queue empty -> Claude writes the next series episode.
NEW_ID=""
if "$PY" -m factory.cloud_scheduler next --github-output | grep -q '^found=false'; then
  T_found=false; T_id=""; T_has_brief=false
  while IFS='=' read -r k v; do
    case "$k" in found) T_found="$v" ;; id) T_id="$v" ;; has_brief) T_has_brief="$v" ;; esac
  done < <("$PY" -m factory.daily next)
  if [[ "$T_found" == "true" && -n "$T_id" ]]; then
    NEW_ID="$T_id"
    if [[ "$T_has_brief" == "false" ]]; then
      echo "queue empty: Claude writes $NEW_ID"
      "$CLAUDE_BIN" -p "Unattended run on the owner's Mac. Use the series-episode skill for video id $NEW_ID (see factory/daily_queue.json). Write explainers/$NEW_ID/research.md, brief.json and factcheck.md (line 1 PASS or FAIL). Canvas templates only, Chirp Charon voice, real https sources, rights_confirmed and synthetic_media_reviewed true (owner's standing yes for this series). Do not build, upload, commit or push, and touch no other files." \
        --max-turns 90 \
        --allowedTools "Read,Write,Edit,Glob,Grep,WebSearch,WebFetch,Task,Skill,Bash(python -m explainer validate:*),Bash(python -m explainer audit:*),Bash(python -m explainer still:*),Bash(python -m explainer templates:*),Bash(python -m explainer schema:*)" \
        || { echo "claude failed"; exit 1; }
    fi
    if head -1 "explainers/$NEW_ID/factcheck.md" 2>/dev/null | grep -q FAIL; then
      "$PY" -m factory.daily mark "$NEW_ID" failed; echo "fact-check FAIL for $NEW_ID"
    elif grep -q '"engine": "blender"' "explainers/$NEW_ID/brief.json"; then
      echo "blender scene in $NEW_ID; not scheduling"
    else
      "$PY" -m factory.daily set-flags "$NEW_ID" && "$PY" -m explainer validate "explainers/$NEW_ID" \
        && "$PY" -m factory.cloud_scheduler add "$NEW_ID" --channel marathi_sense \
        && "$PY" -m factory.daily mark "$NEW_ID" scripted
    fi
  fi
fi

# 3. Build today's item (or nothing on a rest day): validate -> build -> QA -> R2 -> YouTube PRIVATE.
"$PY" -m factory.cloud_scheduler run; status=$?

# 4. Record progress on $REF.
git add factory/published_ledger.json factory/schedule.json factory/daily_queue.json
[[ -n "$NEW_ID" && -d "explainers/$NEW_ID" ]] && git add "explainers/$NEW_ID"
if ! git diff --cached --quiet; then
  git -c user.name="local-factory" -c user.email="local-factory@users.noreply.github.com" \
    commit -q -m "chore(factory): local run $(date +%Y-%m-%dT%H:%M)"
  for n in 1 2 3; do git pull -q --rebase origin "$REF" && git push -q origin "HEAD:$REF" && break; sleep 10; done
fi
echo "=== done (exit $status)"
exit $status
