"""Renderer agent: builds the 1080x1920 vertical MP4 from the brief and narration.

Output spec (checked again by the QC agent):
  H.264 yuv420p, 1080x1920, 30 fps, AAC 48 kHz stereo, faststart,
  loudness normalised to -14 LUFS integrated with a -1 dBTP true-peak ceiling.
"""
from __future__ import annotations

import shutil
import textwrap
from pathlib import Path

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.media import require, require_filter, run

WIDTH, HEIGHT, FPS = 1080, 1920, 30
TARGET_LUFS, TRUE_PEAK = -14, -1
BACKGROUND = "0x17243a"


class RendererAgent(Agent):
    name = "renderer"
    requires = "narrated"
    produces = "rendered"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        require("ffmpeg", "ffprobe")
        require_filter("drawtext")
        work = ctx.job_dir(job["id"]) / "render"
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        tracks = job["artifacts"].get("narration")
        if not tracks:
            raise GateError("Run the narrator first")
        font_filter = ""
        font = ctx.options.get("font")
        if font:
            src = Path(font).expanduser()
            if not src.is_file():
                raise GateError("Font file not found")
            shutil.copyfile(src, work / "font.ttf")
            font_filter = ":fontfile=font.ttf"
        bg = ctx.options.get("background", BACKGROUND)
        for i, (scene, track) in enumerate(zip(job["brief"]["scenes"], tracks)):
            (work / f"card{i}.txt").write_text(textwrap.fill(scene["text"], width=23, break_long_words=False), encoding="utf-8")
            audio = ["-i", track["audio"]] if track["audio"] else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            text = (f"drawtext=textfile=card{i}.txt:expansion=none:fontsize=64:fontcolor=white:line_spacing=22"
                    f":x=(w-text_w)/2:y=(h-text_h)/2{font_filter}")
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
                 "-f", "lavfi", "-i", f"color=c={bg}:s={WIDTH}x{HEIGHT}:r={FPS}", *audio,
                 "-vf", text, "-af", "aresample=48000,apad", "-t", str(track["seconds"]),
                 "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-ar", "48000", "-ac", "2", f"scene{i}.mp4"], cwd=work)
        (work / "concat.txt").write_text("".join(f"file 'scene{i}.mp4'\n" for i in range(len(tracks))), encoding="utf-8")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-f", "concat", "-safe", "1",
             "-i", "concat.txt", "-c", "copy", "joined.mp4"], cwd=work)
        has_voice = any(t["audio"] for t in tracks)
        audio_filter = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11,aresample=48000" if has_voice else "anull"
        final = ctx.job_dir(job["id"]) / "final.mp4"
        if final.exists():
            final.unlink()
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-i", "joined.mp4",
             "-c:v", "copy", "-af", audio_filter, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
             "-movflags", "+faststart", str(final)], cwd=work)
        return AgentResult(True, {"video": str(final), "loudness_normalised": has_voice})
