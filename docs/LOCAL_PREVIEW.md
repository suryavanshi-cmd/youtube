# Local preview quickstart

This is an offline scaffold, not autonomous content research or a full animation generator. Existing upload.py is unchanged; never run it while testing the factory. No factory command posts or accesses platform credentials.

From ~/youtube-automation:
```bash
git pull --ff-only origin main
python -m unittest discover -s tests -v
python -m factory status
python -m factory validate --brief factory/examples/original_story.json
brew install ffmpeg
python -m factory render --brief factory/examples/original_story.json --out videos/preview.mp4
python -m factory queue --brief factory/examples/original_story.json
```

Renderer requires FFmpeg compiled with drawtext and libx264. Output is a silent text-card MP4 by default. Optional narration: add --tts say --voice Samantha on macOS if installed; run say -v '?' to list voices. Linux: install espeak-ng and select a compatible voice. For Devanagari provide a suitable licensed font via --font; verify shaping, pronunciation and layout manually. Do not assume the default font supports Marathi. Preview renderer is not a cinematic AI video provider. Factual briefs require HTTPS citations and explicit rights, audience, synthetic-media review flags, which are declarations and not automated fact-checking. Review every generated asset. Local SQLite reserves draft slots only; no cross-run cloud quota or actual publishing state exists. Two platform drafts consume two slots; a five-slot cap may leave one unused when both platforms are requested together.

CI only runs offline tests and validation. No secrets, upload, cron or publication. No automatically generated trending scripts yet; create a source-backed brief first.
