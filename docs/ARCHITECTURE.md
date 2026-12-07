# Architecture

## Pipeline

```
research → scriptwriter → (human fact-check) → compliance → narrator → renderer → qc
        → reviewer (human) → scheduler → publisher → analytics → research
```

One **job** = one brief. The job id is the SHA-256 of the brief, so the same brief
never produces two jobs, and an edited brief is a new job.

## Job states (`agents/core/state.py`)

```
brief_ready → compliant → narrated → rendered → qc_passed → approved → scheduled → published
     │                                    │            │                    │
     └→ blocked_compliance                └→ qc_failed └→ rejected          └→ publish_failed
```

Allowed moves are enforced in SQLite with `BEGIN IMMEDIATE` and every move is
written to the `events` table (who, when, from, to, note). Blocked states can be
retried after the cause is fixed. The orchestrator resumes from the job's current state.

## Storage

- `logs/studio.sqlite3`: `jobs`, `events`, `slots` (publishing reservations), `metrics` (analytics).
- `videos/jobs/<job>/`: narration, render scratch, `final.mp4`, `stills/`.
- Both are git-ignored and local to the Mac. SQLite is fine for one machine; running
  from several machines or CI at once needs a shared database before caps are trustworthy.

## Safety rails

- Publishing switch (`publishing_enabled`) and per-channel `enabled`, both off by default.
- Compliance gate is mandatory and runs before any media work.
- A human approval is recorded before scheduling; the publisher re-checks it.
- Private uploads by default; public or scheduled needs `--approve-publish`.
- Official APIs only. No scraping, no re-uploads, no Content ID evasion.
- Uploads are recorded per platform as they finish; re-runs skip finished platforms.

## Media spec

1080x1920, 30 fps, H.264 yuv420p, AAC 48 kHz stereo, faststart; voiced videos
normalised to -14 LUFS integrated with -1 dBTP true peak. QC enforces all of it.

## Dependencies

Agents use only the Python standard library plus FFmpeg. The YouTube publisher
needs `requirements.txt` (Google API client). Optional: Ollama for local LLM drafts.
