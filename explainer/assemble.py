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
from .paths import FONTS, ROOT, build_dir, out_video
from .tts import probe_seconds


def _q(p: str) -> str:
    """Quote a path for an ffmpeg filter argument."""
    return "'" + p.replace("\\", "/").replace("'", r"'\''").replace(":", r"\:") + "'"


def assemble(brief: Brief, timing: dict, log=print, crf: int = 18) -> Path:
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

    inputs = ["-f", "concat", "-safe", "0", "-i", "concat.txt"]
    m = brief.music
    if m.source == "procedural":
        inputs += ["-i", "music.wav"]
    elif m.source == "file":
        src = Path(m.file) if Path(m.file).is_absolute() else ROOT / m.file
        inputs += ["-stream_loop", "-1", "-i", str(src)]
    else:
        inputs += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]

    fc, vo_labels = [], []
    has_vo = brief.voice.provider != "none"
    for sc in timing["scenes"]:
        if not has_vo:
            break
        inputs += ["-i", str(Path("vo") / f"{sc['index'] + 1:02d}.wav")]
        idx = 1 + len(vo_labels) + 1
        ms = int(round((sc["start"] + sc["vo_offset"]) * 1000))
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}:all=1[v{idx}]")
        vo_labels.append(f"[v{idx}]")

    ass = bd / "captions.ass"
    fontsdir = os.path.relpath(FONTS, bd)
    vchain = f"[0:v]ass={_q('captions.ass')}:fontsdir={_q(fontsdir)},format=yuv420p[v]" if ass.exists() else "[0:v]format=yuv420p[v]"
    fc.append(vchain)
    fc.append(f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},volume={m.volume}[mus]")
    if vo_labels:
        fc.append("".join(vo_labels) + f"amix=inputs={len(vo_labels)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[vo]")
        if m.duck:
            fc.append("[vo]asplit=2[vo1][vosc]")
            fc.append("[mus][vosc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350:makeup=1[duck]")
            fc.append("[vo1][duck]amix=inputs=2:normalize=0[mix]")
        else:
            fc.append("[vo][mus]amix=inputs=2:normalize=0[mix]")
    else:
        fc.append("[mus]anull[mix]")
    fc.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")

    out = out_video(brief.id)
    tmp = bd / "final.mp4"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
           "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
           "-t", f"{total:.3f}", "-r", str(fps),
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", str(tmp.name)]
    (bd / "assemble.cmd.txt").write_text(shlex.join(cmd), encoding="utf-8")
    log("  [ffmpeg] assembling final video")
    subprocess.run(cmd, cwd=bd, check=True)
    shutil.copyfile(tmp, out)
    # cover frame for thumbnails / social
    hook_t = min(1.4, timing["scenes"][0]["seconds"] - 0.1)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{hook_t:.2f}", "-i", str(out),
                    "-frames:v", "1", "-q:v", "2", str(out.with_suffix(".jpg"))], check=True)
    write_upload_meta(brief, timing, out)
    return out


def description(brief: Brief) -> str:
    d = brief.description.strip()
    if brief.sources:
        d += "\n\nसंदर्भ / Sources:\n" + "\n".join(f"• {s}" for s in brief.sources)
    if brief.voice.provider in ("edge", "elevenlabs", "sarvam", "google"):
        d += "\n\nVoiceover: AI text-to-speech. Visuals and music generated in code."
    return d[:4900]


def write_upload_meta(brief: Brief, timing: dict, out: Path) -> Path:
    meta = {
        "file": str(out.relative_to(ROOT)),
        "title": brief.title,
        "description": description(brief),
        "tags": brief.tags,
        "category": "27",  # Education
        "made_for_kids": brief.made_for_kids,
        "seconds": timing["total"],
        "channel": brief.channel,
    }
    cmd = ["python", "upload.py", "--file", meta["file"], "--title", meta["title"],
           "--description", meta["description"], "--category", "27",
           "--made-for-kids" if brief.made_for_kids else "--not-made-for-kids"]
    if brief.tags:
        cmd += ["--tags", *brief.tags]
    meta["upload_command"] = shlex.join(cmd)
    p = out.with_suffix(".json")
    p.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return p
