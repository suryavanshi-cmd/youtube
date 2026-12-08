# Audio synchronization — source-backed engineering analysis

## What already works
explainer/tts.py synthesizes per scene, converts to 48 kHz mono WAV, measures duration using FFprobe, then expands each scene to max(planned seconds, lead + VO + tail), snapped up to frame boundaries. Default lead/tail in brief.py are 0.15/0.35 seconds. Timing drives both rendering engines. assemble.py places narration at scene start + voice offset and mixes it with music. This is already audio-first at scene level.

## Actual gaps (static review; reproduce before changing)
- Sarvam/Google/file/none paths have no measured word boundaries in current implementation; estimate_words distributes duration by rough grapheme weights. Estimated words cannot certify exact karaoke or semantic animation.
- Edge and ElevenLabs provide timing metadata, but align_to_text uses substring matching within a short lookahead and interpolates unmatched words. Repeated words, punctuation, normalization and English-to-Marathi expansions can misalign. Minimum interpolation step may extend beyond a narrow gap; validate bounds and monotonicity.
- Blender job.json currently carries scene, theme, frames, fps and render settings; not words or cue map. Ctx exposes duration and template update(ctx,t), so semantic timing can be added without replacing templates. HTML already receives timing but host mouth movement is word-window approximation, not phoneme/viseme accuracy.
- load_timing checks scene count only. Same-count script edits, voice changes and FPS changes can leave stale timing. Partial voice runs may reuse old WAV/word files for nonselected scenes even if their inputs changed. Cache key for recorded file path does not include its contents. Validate all dependencies before rendering.
- Existing frame arithmetic rounds floating seconds and accumulated scene offsets. Use integer frame/sample coordinates as canonical, not repeatedly rounded seconds. ASS centisecond and FFmpeg millisecond delays add quantization; test final mux separately.
- assemble.py validates clip duration within 1.5 frames but not content identity; same-length stale render can pass. QA verifies audio stream exists, not that narration is audible or aligned. Silent preview must never pass a publication gate.
- Blender engine deletes prior frame directory when rerendering; interrupted render recovery and atomic final outputs are improvement opportunities.
- Existing voice providers are Edge, Sarvam, Google, ElevenLabs, file and none; Azure is a proposed official provider, not implemented. Confirm live API compatibility, terms and pricing before adding it.

## Proposed master timing contract (extend current timing.json)
Version, brief_hash, provider/model/voice/settings, fps numerator/denominator, sample_rate, per-scene content hash and audio SHA256, start_frame (zero based inclusive), end_frame (exclusive), voice_start_sample, voice_sample_count, words and semantic cues. Every word/cue carries source (provider, forced_alignment, estimated), confidence or unknown, occurrence ID and start/end sample. Keep relative/global coordinate fields explicit. Store caption text separately from spoken phonetic text with mapping IDs.

At 30 fps and 48 kHz, each frame is 1600 samples. Frames = ceil((lead_samples + voice_samples + tail_samples)/1600), bounded below by planned frames. For 24/25/60 fps use corresponding rational arithmetic. Start frames are prefix sums. For a cue at scene-local sample S including lead, nearest frame = round(S*fps/sample_rate); Blender scene-local frame number = 1 + that offset. Ensure result is within scene; define whether a cue may occur early (nearest) or only on/after spoken onset (ceil). Do not double-add lead: current timing words already include lead.

Example: 4.2s voice = 201600 samples, lead 7200, tail 16800; minimum 141 frames / 4.7s at 30fps. A cue at 1.4s into voice starts 1.55s into scene, nearest frame offset 47 (explicit half-up rounding), Blender local frame 48. This is an illustration, not measured GPU audio.

## Proposed alignment strategy
Use provider word boundaries when reliable; preserve raw events and validate them against actual decoded WAV. For Sarvam or other providers without boundaries, evaluate Marathi-capable forced alignment or ASR timestamp alignment against exact transcript. Validate with native-speaker annotated samples; do not assume any model supports Marathi accurately. Use phrase-level clips as a deterministic fallback for semantic events; concatenate with measured samples and controlled pauses. Mark estimates as preview-only. Word boundary metadata is not phoneme lip-sync.

Pronunciation: preserve on-screen GPU / CUDA / 60 FPS, while voiceover uses जीपीयू / कुडा / साठ एफपीएस. Maintain reviewed pronunciation dictionary, stable token IDs and mapping from displayed phrase to spoken phrase. Do not blindly replace substrings or use timestamps from the unnormalized script.

## Existing-video mode
For a fixed silent video with exact slide boundaries, fit scene voice to slot after accounting for pauses. If required tempo exceeds 1.25x (proposed max, calibrated by ear), reject or rewrite and regenerate; never truncate or overlap. Remeasure actual processed audio, scale timestamps or realign. Prefer lengthening/re-rendering scenes for code-generated videos. Use exact frame/sample duration, explicit stream mapping and verify final output. No manual timing entry for newly generated scenes.

## Why exactness has two meanings
Frame scheduling can be deterministic within one frame of the input timing. Acoustic alignment accuracy depends on the provider/alignment model and must be measured against human reference; do not promise perfect word synchronization merely because frame conversion is correct.
