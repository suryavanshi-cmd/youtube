# QC agent (automated gate)

**Job:** refuse any render that is not upload-ready, and give the reviewer stills to look at.

| Check | Pass when |
|---|---|
| file_exists | non-empty file |
| container_mp4 | MP4 container |
| video_codec | H.264 |
| resolution_1080x1920 | exactly 1080x1920 (9:16) |
| frame_rate | 30 fps |
| pixel_format | yuv420p |
| duration | 3–90 s and within 1 s of the planned length |
| audio_stream | AAC 48 kHz stereo |
| faststart | `moov` atom before `mdat` |
| loudness_-14_LUFS | voiced videos: -14 ± 1.5 LUFS integrated |
| true_peak_-1_dBTP | voiced videos: true peak ≤ -0.8 dBTP |
| no_black_frames | ≤ 10% of runtime black |
| preview_stills_not_blank | stills at 10%, 50%, 90% each have visible contrast |

Stills are written to `videos/jobs/<job>/stills/`. A failed job moves to `qc_failed`
with every failing check listed. Thresholds live in `SPEC` in `agent.py`.

Run it on any file: `python -m agents qc --file videos/some.mp4`.
