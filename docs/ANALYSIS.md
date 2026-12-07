# Analysis: where the studio stands (2026-12-07)

## What was in the repo before

- `upload.py`: a solid manual YouTube uploader (resumable, private by default).
- `factory/`: one 141-line CLI doing validation, queueing and rendering together, 6 tests.
- Docs for launch gates, secrets, research and local preview. 10 channels configured, all disabled.

## What this restructure adds

| Area | Before | Now |
|---|---|---|
| Structure | one `factory` module | 10 agents + orchestrator, each with its own folder and README |
| State | draft reservations only | full job state machine with event log, resumable |
| Rights | one boolean | compliance agent: rights, audience, AI disclosure, cited sources, asset licences, copyright-evasion phrases |
| Audio | silent or raw TTS | per-scene narration, loudness normalised to -14 LUFS / -1 dBTP |
| QC | none | 13 automated checks + 3 preview stills with a blank-frame gate |
| Review | implicit | explicit approve/reject with name and reason |
| Publishing | separate script | publisher agent behind 4 gates, idempotent per platform |
| Feedback | none | analytics import + report + suggestions for research |
| Research/writing | manual | prompts + `manual` / `ollama` providers with validation |
| Tests | 6 | 24, including real renders when ffmpeg is present |

## Gaps and risks, in priority order

1. **Visual quality.** The renderer makes text cards on a solid background. Good for
   testing the pipeline, not yet for growth. Next: licensed stock / generated b-roll
   scenes, Ken Burns on stills, animated captions, brand intro/outro per channel.
2. **Devanagari rendering.** Needs a licensed Devanagari font passed with `--font`;
   check shaping in the QC stills before approving any Marathi/Hindi video.
3. **Voice.** macOS `say` voices for Marathi are limited. A licensed TTS (or your own
   recordings via `--tts files`) will matter most for Marathi Sense.
4. **Per-channel OAuth.** Only Marathi Sense can use the legacy `token.json`. Every other
   channel needs its own `<PREFIX>_YOUTUBE_TOKEN_JSON`, and the upload scope can't verify
   which channel the token belongs to, so check in Studio after the first private upload.
5. **Instagram.** Not built: needs a professional account, a public video URL and the
   Graph API container flow.
6. **Analytics API.** Reports come from Studio CSV exports today; direct API pulls need
   the `yt-analytics.readonly` scope.
7. **Single machine.** Caps and state live in local SQLite. Fine on the Mac mini; not for
   parallel runs from CI.

## Suggested next steps

1. Run `python -m agents run --brief briefs/examples/marathi_sense_launch.json --font <Devanagari font>`
   on the Mac and judge the stills.
2. Pick the narration route for Marathi (recorded vs licensed TTS).
3. Add a b-roll scene type to the renderer.
4. First private upload for Marathi Sense through `publish` after enabling only that channel.
5. After 7 days, import the Studio CSV and let analytics steer the next research round.

## Not included

The music-video-to-shorts engine described in earlier project notes
(`~/Desktop/LOCAL_AGENTS/music-studio`) was not found on the Mac when this was built,
so it isn't merged here. If it lives elsewhere it can be added as a `clips` agent that
feeds the same compliance → QC → review → publish chain.
