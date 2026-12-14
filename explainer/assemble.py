"""Final assembly: scene clips + captions + voiceover + ducked music -> MP4.

One video encode, one audio pass (sidechain ducking + EBU R128 loudnorm to
-14 LUFS, the YouTube playback target).
"""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path

from .brief import Brief
from .paths import FONTS, ROOT, build_dir, ffmpeg_bin, out_video
from .tts import probe_seconds, timing_fingerprint


def _q(p: str) -> str:
    """Quote a path for an ffmpeg filter argument."""
    return "'" + p.replace("\\", "/").replace("'", r"'\''").replace(":", r"\:") + "'"


def assemble(brief: Brief, timing: dict, log=print, crf: int = 18) -> Path:
    if timing.get("fingerprint") and timing["fingerprint"] != timing_fingerprint(brief):
        raise RuntimeError("timing.json does not match current brief — run `voice` first")
    bd = build_dir(brief.id)
    sd = bd / "scenes"
    fps = brief.format.fps
    clips = []
    for sc in timing["scenes"]:
        p = sd / f"{sc['index'] + 1:02d}.mp4"
        if not p.exists():
            raise RuntimeError(f"missing scene clip {p.name}; run render first")
        got = probe_seconds(p)
        if abs(got - sc["seconds"]) > 1.5 / fps:
            raise RuntimeError(f"{p.name} is {got:.2f}s but timing says {sc['seconds']:.2f}s — re-render it (timing changed)")
        clips.append(p)
    (bd / "concat.txt").write_text("".join(f"file 'scenes/{c.name}'\n" for c in clips), encoding="utf-8")
    total = timing["total"]

    # Two passes: (1) mix voice + ducked music to one master WAV, (2) one video encode that muxes it.
    # One graph with every voice file as its own input deadlocked ffmpeg 9.1 at the first scene cut
    # (14 inputs, loudnorm look-ahead); the audio pass alone takes seconds.
    ainputs: list[str] = []
    m = brief.music
    if m.source == "procedural":
        ainputs += ["-i", "music.wav"]
    elif m.source == "file":
        src = Path(m.file) if Path(m.file).is_absolute() else ROOT / m.file
        ainputs += ["-stream_loop", "-1", "-i", str(src)]
    else:
        ainputs += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]

    fc, vo_labels = [], []
    has_vo = brief.voice.provider != "none"
    for sc in timing["scenes"]:
        if not has_vo:
            break
        ainputs += ["-i", str(Path("vo") / f"{sc['index'] + 1:02d}.wav")]
        idx = 1 + len(vo_labels)
        ms = int(round((sc["start"] + sc["vo_offset"]) * 1000))
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}:all=1[v{idx}]")
        vo_labels.append(f"[v{idx}]")

    fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},volume={m.volume}[mus]")
    if vo_labels:
        fc.append("".join(vo_labels) + f"amix=inputs={len(vo_labels)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[voraw]")
        # Broadcast vocal mastering chain: strip sub-80Hz rumble, warm 3kHz presence, even vocal dynamics
        fc.append("[voraw]highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2.2,acompressor=threshold=-18dB:ratio=3:attack=8:release=120[vo]")
        if m.duck:
            fc.append("[vo]asplit=2[vo1][vosc]")
            fc.append("[mus][vosc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350:makeup=1[duck]")
            fc.append("[vo1][duck]amix=inputs=2:normalize=0[mix]")
        else:
            fc.append("[vo][mus]amix=inputs=2:normalize=0[mix]")
    else:
        fc.append("[mus]anull[mix]")
    fc.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    acmd = [ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", *ainputs,
            "-filter_complex", ";".join(fc), "-map", "[a]", "-t", f"{total:.3f}",
            "-c:a", "pcm_s24le", "-ar", "48000", "mix.wav"]

    ass = bd / "captions.ass"
    fontsdir = os.path.relpath(FONTS, bd)
    vchain = f"[0:v]ass={_q('captions.ass')}:fontsdir={_q(fontsdir)},format=yuv420p[v]" if ass.exists() else "[0:v]format=yuv420p[v]"

    out = out_video(brief.id)
    tmp = bd / "final.mp4"
    codec = os.environ.get("MX_VIDEO_CODEC", "libx264")
    vopts = ["-c:v", codec]
    if codec == "libx264":
        vopts += ["-preset", "medium", "-crf", str(crf), "-profile:v", "high"]
    elif codec == "h264_nvenc":
        vopts += ["-preset", "p5", "-cq", str(crf)]
    elif codec == "h264_videotoolbox":
        vopts += ["-q:v", "65"]
    cmd = [ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
           "-i", "mix.wav", "-filter_complex", vchain, "-map", "[v]", "-map", "1:a",
           "-t", f"{total:.3f}", "-r", str(fps),
           *vopts,
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", str(tmp.name)]
    (bd / "assemble.cmd.txt").write_text(shlex.join(acmd) + "\n" + shlex.join(cmd), encoding="utf-8")
    log("  [ffmpeg] mixing audio")
    subprocess.run(acmd, cwd=bd, check=True)
    log("  [ffmpeg] assembling final video")
    subprocess.run(cmd, cwd=bd, check=True)
    tmp_out = out.with_name(f".{out.name}.tmp")
    shutil.copyfile(tmp, tmp_out)
    tmp_out.replace(out)
    # cover frames for A/B thumbnail testing (hook, mid-reveal, climax)
    hook_t = min(1.4, timing["scenes"][0]["seconds"] - 0.1)
    covers = [
        (out.with_suffix(".jpg"), max(0.0, hook_t)),
        (out.with_name(f"{out.stem}_mid.jpg"), max(0.0, total * 0.45)),
        (out.with_name(f"{out.stem}_climax.jpg"), max(0.0, total * 0.78)),
    ]
    for cov_path, ts in covers:
        subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(out),
                        "-frames:v", "1", "-q:v", "2", str(cov_path)], check=True)
    write_upload_meta(brief, timing, out, [c[0] for c in covers])
    return out


def description(brief: Brief) -> str:
    d = brief.description.strip()
    if brief.sources:
        d += "\n\nसंदर्भ / Sources:\n" + "\n".join(f"• {s}" for s in brief.sources)
    if brief.voice.provider in ("edge", "elevenlabs", "sarvam", "google"):
        d += "\n\nVoiceover: AI text-to-speech. Visuals and music generated in code."
    return d[:4900]


def write_upload_meta(brief: Brief, timing: dict, out: Path, covers: list[Path] | None = None) -> Path:
    meta = {
        "file": str(out.relative_to(ROOT)),
        "title": brief.title,
        "title_variants": getattr(brief, "title_variants", []),
        "strategy": getattr(brief, "strategy", ""),
        "platform": getattr(brief, "platform", "both"),
        "cover_variants": [str(c.relative_to(ROOT)) for c in (covers or [out.with_suffix(".jpg")])],
        "description": description(brief),
        "tags": brief.tags,
        "category": "27",  # Education
        "made_for_kids": brief.made_for_kids,
        "seconds": timing["total"],
        "channel": brief.channel,
    }
    cmd = ["python", "upload.py"]
    if brief.channel and brief.channel != "marathi_sense":
        cmd += ["--channel", brief.channel]
    cmd += ["--file", meta["file"], "--title", meta["title"],
            "--description", meta["description"], "--category", "27",
            "--made-for-kids" if brief.made_for_kids else "--not-made-for-kids"]
    if brief.tags:
        cmd += ["--tags", *brief.tags]
    meta["upload_command"] = shlex.join(cmd)
    p = out.with_suffix(".json")
    p.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return p
