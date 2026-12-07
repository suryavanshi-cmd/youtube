# Local preview quickstart

From ~/youtube-automation:

```bash
git pull --ff-only origin main
brew install ffmpeg-full    # plain Homebrew ffmpeg lacks drawtext
export PATH="/opt/homebrew/opt/ffmpeg-full/bin:$PATH"
python -m unittest discover -s tests -v
python -m agents status
python -m agents validate --brief briefs/examples/original_story.json
python -m agents run --brief briefs/examples/original_story.json
python -m agents jobs
```

The render lands in `videos/jobs/<job>/final.mp4`, with QC stills in `stills/`.
Nothing is uploaded; `run` always stops at the review gate.

- Narration: `--tts say --voice Samantha` on macOS (`say -v '?'` lists voices),
  `--tts espeak-ng --voice <v>` on Linux, or `--tts files` with `"audio": "path"` on each scene.
- Devanagari: pass a licensed font with `--font`; check shaping in the stills.
- QC any file: `python -m agents qc --file videos/some.mp4 [--voiced]`.

Factual briefs need HTTPS sources cited in the description, plus explicit rights,
audience and synthetic-media flags. These are declarations, not automated fact-checks:
review every generated asset yourself.
