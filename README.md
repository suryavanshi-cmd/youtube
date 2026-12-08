# YouTube Automation

**New:** Marathi explainer video factory (TTS, canvas + Blender scenes, karaoke captions, music) — see [docs/EXPLAINER.md](docs/EXPLAINER.md).

Upload existing videos using Python and YouTube Data API v3. Private by default; explicit approval for publishing.

## Setup
1. Create a YouTube channel and a Google Cloud project.
2. Enable YouTube Data API v3: https://console.cloud.google.com/apis/library/youtube.googleapis.com
3. Configure Google Auth Platform, add your Google account as a test user if required, and create a Desktop OAuth client: https://console.cloud.google.com/auth/clients
4. Download the OAuth JSON as client_secrets.json in this folder. Never commit it.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p videos
python upload.py --file videos/video.mp4 --title "First video" --not-made-for-kids
```

Choose the audience flag truthfully. First run opens Google authorization in your browser. Select the correct channel. The token is stored locally and refreshed when possible.

For public publishing add --privacy public --approve-publish. For scheduled publishing use --publish-at with a future ISO-8601 timestamp including timezone and --approve-publish. YouTube API/project restrictions may prevent public visibility. Check YouTube Studio after upload. External OAuth testing refresh tokens may expire after seven days.

The script uses resumable chunks and retries within a run. It does not persist upload sessions across process restarts or prevent duplicate uploads; verify Studio before rerunning after an uncertain failure. Do not upload content you lack permission to publish.

Official guide: https://developers.google.com/youtube/data/guides/uploading_a_video

## Local environment and GitHub Actions
Copy .env.example to .env. Set YOUTUBE_CLIENT_SECRETS_JSON to the single-line desktop OAuth JSON (or use client_secrets.json). Run `python upload.py --authorize` to generate token.json without uploading. Set YOUTUBE_TOKEN_JSON in .env to the single-line token JSON if desired; otherwise token.json is used. Environment variables take precedence over .env. Remove stale token JSON from .env after reauthorization.

For GitHub Actions, set repository secret YOUTUBE_TOKEN_JSON to the complete token.json and VIDEO_URL to a direct HTTPS video download URL. Run Upload YouTube video from Actions. No client JSON is required in CI. Refresh tokens must remain valid; external OAuth testing tokens generally expire in seven days. Never rerun an uncertain upload without checking YouTube Studio. The workflow is manual, not a daily queue.

## Folder structure
```
.
├── AGENTS.md                    # shared instructions for all coding agents (commands, gotchas, safety, done)
├── CLAUDE.md                    # @AGENTS.md + Claude Code workflow
├── .mcp.json                    # team MCP servers
├── .claude/
│   ├── settings.json            # permissions + hooks (guard-upload, validate-brief, stop-gate)
│   ├── hooks/                   # hook scripts
│   ├── rules/                   # path-scoped rules
│   ├── skills/                  # marathi-explainer, make-video, write-spec, new-scene-template, pick-voice, publish-video
│   └── agents/                  # research → script → fact-check → scenes → blender → QA → publish, + spec-reviewer
├── specs/<NNN>/spec.md          # requirements with acceptance criteria (AC-n)
├── docs/                        # STRATEGY, ALGORITHMS, EXPLAINER, ARCHITECTURE, decisions/ (ADRs)
├── codex/                       # GPT/Codex handoff
├── explainer/                   # video pipeline (+ CLAUDE.md)
├── explainers/<id>/brief.json   # one folder per video
├── factory/                     # drafts + channels.json (+ CLAUDE.md)
├── tests/
└── upload.py                    # manual, private-by-default uploader
```

## Quick start
```bash
pip install -r requirements.txt -r explainer/requirements.txt
python -m playwright install chromium
python -m explainer setup
export SARVAM_API_KEY=...        # realistic Marathi voice (optional; edge-tts is free)
python -m explainer build explainers/fastest-cpu-gpu-2026
```
In Claude Code: `/make-video UPI कसं काम करतं` runs research → script → fact-check → scenes → render → QA.
