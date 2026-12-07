# YouTube Automation: content studio agents

A local-first studio that turns researched, original ideas into vertical
(1080x1920) shorts for YouTube and Instagram, one small agent per job, with
rights, QC and human-review gates before anything is published.

**Safe by default:** publishing is off in `config/channels.json`, every channel is
disabled, and nothing uploads without a recorded human approval.

## Folder structure

```
.
├── agents/                  # one folder per agent (code + README, prompt.md where an LLM helps)
│   ├── core/                # shared: config, brief schema, SQLite job state, ffmpeg helpers, LLM providers
│   ├── research/            # 1. topic -> cited original ideas
│   ├── scriptwriter/        # 2. idea -> draft brief (scenes, title, description)
│   ├── compliance/          # 3. GATE: rights, audience, AI disclosure, sources, no copyright evasion
│   ├── narrator/            # 4. voice per scene (macOS say, espeak-ng, your files) or silent
│   ├── renderer/            # 5. 1080x1920 H.264 MP4, -14 LUFS / -1 dBTP
│   ├── qc/                  # 6. GATE: 13 automated checks + preview stills
│   ├── reviewer/            # 7. GATE: a person approves or rejects
│   ├── scheduler/           # 8. daily caps per channel/platform and overall
│   ├── publisher/           # 9. official APIs only (YouTube Data API v3; Instagram planned)
│   ├── analytics/           # 10. Studio CSV -> report -> back into research
│   └── orchestrator/        # runs the chain, resumable, logs every step
├── config/channels.json     # 10 channels, caps, timezone, publishing switch
├── briefs/
│   ├── examples/            # ready-made briefs
│   ├── ideas/               # research output
│   └── drafts/              # scriptwriter output (needs your review)
├── docs/                    # architecture, agents, analysis, launch, secrets, research
├── tests/                   # unittest suite (24 tests; renders real video when ffmpeg exists)
├── .claude/agents/          # Claude Code sub-agents that operate each stage
├── upload.py                # manual one-off uploader (unchanged usage)
└── .github/workflows/       # offline CI + manual upload workflow
```

Generated files go to `videos/jobs/<job>/` and `logs/` (both git-ignored).

## Quick start (Mac mini)

```bash
cd ~/youtube-automation
git pull
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
brew install ffmpeg-full                      # Homebrew's plain ffmpeg has no drawtext filter
export PATH="/opt/homebrew/opt/ffmpeg-full/bin:$PATH"

python -m unittest discover -s tests -v
python -m agents status
python -m agents run --brief briefs/examples/original_story.json      # renders + QC, stops for review
open videos/jobs/*/final.mp4
python -m agents review --job <id> --approve --by Gaurav
python -m agents schedule --job <id> --platform youtube
python -m agents publish --job <id> --dry-run
```

Marathi/Hindi text needs a Devanagari font: add `--font /path/NotoSansDevanagari-Regular.ttf`.
Narration: `--tts say --voice <name>` (macOS) or `--tts files` with per-scene `"audio"` in the brief.

## Full flow

```
research ─▶ scriptwriter ─▶ [you fact-check + set rights flags] ─▶ compliance ─▶ narrator
   ▲                                                                                │
   │                                                                                ▼
analytics ◀── publisher ◀── scheduler ◀── [you approve] ◀── reviewer ◀── qc ◀── renderer
```

See [docs/AGENTS.md](docs/AGENTS.md) for every agent's inputs, outputs and gates,
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the state machine, and
[docs/ANALYSIS.md](docs/ANALYSIS.md) for what's done, what's missing and what's next.

## Manual upload (unchanged)

`upload.py` still uploads one existing file. Private by default; public or scheduled
needs `--approve-publish`.

```bash
python upload.py --authorize
python upload.py --file videos/video.mp4 --title "First video" --not-made-for-kids
```

Setup for OAuth (Google Cloud project, YouTube Data API v3, Desktop OAuth client saved as
`client_secrets.json`) and the GitHub Actions upload workflow are in [docs/SECRETS.md](docs/SECRETS.md).
Do not upload content you lack permission to publish.
