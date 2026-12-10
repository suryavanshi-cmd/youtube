# 06 Mac setup and fixes that worked

One-time:
```
cd ~/youtube-automation
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r explainer/requirements.txt
python -m playwright install chromium
brew install ffmpeg
python -m explainer setup
```

| Problem | Fix |
|---|---|
| `fatal: Need to specify how to reconcile divergent branches` | `git stash -u && git pull --rebase origin main && git stash pop` |
| `ModuleNotFoundError: numpy` | packages not in this Python → activate `.venv` and pip install (above) |
| zsh `parse error near ')'` when pasting | don't paste lines with `# comments (…)`; or `setopt interactivecomments` |
| Browser shows "Welcome to the OpenAI API" on :8787 | another app owns 8787 → dashboard uses 8790 |
| `ERR_CONNECTION_REFUSED` | `bash deploy/macos/install.sh stop; pkill -f "dashboard serve"; bash deploy/macos/install.sh`, wait 5 s, check `/healthz`, read `logs/dashboard.log` |
| `.env` not loaded in new Terminal | `set -a; source .env; set +a` |
| Google TTS test | `curl … text:synthesize?key=$GOOGLE_TTS_API_KEY` with voice `mr-IN-Chirp3-HD-Charon` (worked) |

Claude's remote access: the desktop app connects `~/youtube-automation` to a Linux VM (read/write files, no GitHub creds,
can't run launchd or open the Mac browser). Commands that must run on the Mac are given to Gaurav to paste.
