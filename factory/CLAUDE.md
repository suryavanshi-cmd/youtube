# factory/ — offline draft factory

- `channels.json` is the channel registry used by both `factory` and `explainer` (language must match the brief).
- Publishing is disabled globally and per channel; keep it that way unless the user explicitly changes policy.
- Commands: `python -m factory status`, `python -m factory validate --brief factory/examples/original_story.json`.
- Design notes: `docs/ARCHITECTURE.md`. Do not invoke `upload.py` from factory code.
