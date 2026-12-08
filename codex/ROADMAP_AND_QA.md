# Implementation roadmap and verification

Priority is Marathi Sense audio synchronization, not launching all ten channels simultaneously.

| ID | Task | Acceptance |
|---|---|---|
| MS-01 | Reproduce current GPU case | Capture actual timing, WAVs, final media and errors; retain original assets |
| MS-02 | Canonical timing/hash manifest | Same-count edit or FPS/voice change invalidates stale timing; partial rerender safe |
| MS-03 | Timing provenance/validation | Reject nonmonotonic, out-of-range, overlapping or low-confidence measured cues; estimates preview only |
| MS-04 | Marathi voice evaluation | Compare existing provider samples by native speaker; add Azure or forced aligner only if needed and validated |
| MS-05 | Semantic cues | Repeated words use unique IDs; both Blender and HTML resolve the same scene-local cue |
| MS-06 | Composition/QA | No missing speech, no unexpected overlap, correct stream durations, captions and cue timing |
| MS-07 | Resumability | Atomic writes, content-addressed assets, unchanged scenes reused; interruption recovery |
| MS-08 | CI and reproducibility | Offline regression suite, synthetic WAV fixture, optional integration render; no secrets/publishing |
| MS-09 | Full 19-scene verification | Native Marathi review, recorded cue errors and complete QA manifest |
| MS-10 | Cloud/publishing readiness | Separate authorized work: durable queue, account binding, dedupe and five total daily platform posts by default |

All tasks above are proposed, not marked complete by this review.

## Tests
- Fixed sample-count WAV at supported FPS values, lead/tail, rounding edges, many scenes without accumulated drift.
- Repeated शब्द, Devanagari combining marks, punctuation, English acronyms, numeric expansions, missing provider words, invalid event durations.
- Changed script/voice/fps with same scene count; recorded source bytes changed at same path; partial regeneration; cache corruption.
- Cue resolution uses local frame 1 for offset zero, never schedules outside clip; cross-engine equivalence.
- Fixed slot overrun at 1.25x cap fails instead of clipping. Synthetic silent placeholder flagged as nonpublishable.
- Verify final audio/video stream start and duration via FFprobe, not just container duration. Account for AAC priming and frame granularity. Test rendered cue position using a visible test marker and known audio marker.
- Manually annotate representative Marathi phrase/word boundaries, report median, p95 and max acoustic alignment error separately from deterministic frame scheduling error. Proposed target scheduling <=1 frame; acoustic thresholds set after voice calibration, not assumed.
- QA report: source hashes, voice/model, timing provenance, scene/word coverage, drift metrics, loudness, output hashes, native-speaker approval. Existing -14 LUFS is a mix target, not a platform guarantee.

## Existing local commands (run from ~/youtube-automation)
```bash
git status --short
git fetch origin
git pull --ff-only origin main
source .venv/bin/activate
python -m unittest discover -s tests -v
python -m explainer validate explainers/gpu-deep-dive
python -m explainer templates
# Offline draft only, can overwrite build/output for this ID: back up prior artifacts or use a separate brief ID first.
MX_VOICE_PROVIDER=none python -m explainer build explainers/gpu-deep-dive --draft
```
Use the existing setup commands in docs/EXPLAINER.md if dependencies are missing. Offline rendering can still require fonts/browser/Blender tools; silent audio is not proof of actual voice synchronization. Real voice step may incur API charges. Never invoke upload.py or dispatch upload.yml as part of this test plan. CI currently installs FFmpeg and runs offline tests; full Blender render and live provider integration are not confirmed.

## Output expected from Codex
Exact baseline and final commit, file-level diff summary, tests run/pass/fail, measured timing evidence, sample media path, unresolved risks, no secrets, no publication. Update these docs if implementation changes the design.
