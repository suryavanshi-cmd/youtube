"""Narrator agent: one voice track per scene, or silence.

Engines: `none` (silent), `say` (macOS), `espeak-ng` (Linux), or `files`
(your own licensed recordings listed in the brief as scenes[i].audio).
"""
from __future__ import annotations

import math
import shutil
from pathlib import Path

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.config import ROOT
from ..core.media import duration, require, run

ENGINES = ("none", "say", "espeak-ng", "files")


class NarratorAgent(Agent):
    name = "narrator"
    requires = "compliant"
    produces = "narrated"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        engine = ctx.options.get("tts", "none")
        voice = ctx.options.get("voice")
        if engine not in ENGINES:
            raise GateError(f"Unknown TTS engine {engine}")
        if engine in ("say", "espeak-ng"):
            require(engine)
            if not voice:
                raise GateError("Pick an explicit voice that supports the channel language (--voice)")
        out_dir = ctx.job_dir(job["id"]) / "narration"
        out_dir.mkdir(parents=True, exist_ok=True)
        tracks = []
        for i, scene in enumerate(job["brief"]["scenes"]):
            seconds, audio = scene["seconds"], None
            if engine == "say":
                text = out_dir / f"scene{i}.txt"
                text.write_text(scene["narration"], encoding="utf-8")
                audio = out_dir / f"scene{i}.aiff"
                run(["say", "-v", voice, "-o", str(audio), "-f", str(text)])
            elif engine == "espeak-ng":
                text = out_dir / f"scene{i}.txt"
                text.write_text(scene["narration"], encoding="utf-8")
                audio = out_dir / f"scene{i}.wav"
                run(["espeak-ng", "-v", voice, "-w", str(audio), "-f", str(text)])
            elif engine == "files":
                src = scene.get("audio")
                if not src:
                    raise GateError(f"Scene {i} has no 'audio' file")
                src_path = ROOT / src if not Path(src).is_absolute() else Path(src)
                if not src_path.is_file():
                    raise GateError(f"Scene {i} audio not found: {src}")
                audio = out_dir / f"scene{i}{src_path.suffix}"
                shutil.copyfile(src_path, audio)
            if audio:
                require("ffprobe")
                length = duration(audio)
                if length < 0.3:
                    raise GateError(f"Scene {i} narration came out empty ({audio.name}); check the TTS engine and voice")
                seconds = max(seconds, math.ceil(length + 0.5))
                if seconds > 20:
                    raise GateError(f"Scene {i} narration is longer than 20s; shorten it")
            tracks.append({"scene": i, "audio": str(audio) if audio else None, "seconds": seconds})
        total = sum(t["seconds"] for t in tracks)
        if total > 90:
            raise GateError(f"Narrated video would be {total}s; keep it under 90s")
        return AgentResult(True, {"narration": tracks, "tts": engine, "voice": voice})
