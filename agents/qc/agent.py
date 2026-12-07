"""QC agent: automated checks on the rendered file, plus preview stills for the human reviewer."""
from __future__ import annotations

import re
import subprocess
from fractions import Fraction
from pathlib import Path

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.media import faststart, loudness, probe, require, run

SPEC = {
    "width": 1080, "height": 1920, "fps": 30, "codec": "h264", "pix_fmt": "yuv420p",
    "audio_codec": "aac", "sample_rate": 48000, "channels": 2,
    "min_seconds": 3, "max_seconds": 90,
    "lufs": -14.0, "lufs_tolerance": 1.5, "max_true_peak": -0.8,
    "max_black_ratio": 0.10, "min_still_contrast": 32,
}


def black_ratio(path: Path, total: float) -> float:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-vf", "blackdetect=d=0.5:pix_th=0.05",
                           "-an", "-f", "null", "-"], capture_output=True, text=True, check=True)
    black = sum(float(d) for d in re.findall(r"black_duration:([\d.]+)", proc.stderr))
    return black / total if total else 1.0


def still_contrast(image: Path) -> int:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(image), "-vf", "signalstats,metadata=print:file=-",
                           "-f", "null", "-"], capture_output=True, text=True, check=True)
    lo = re.search(r"YMIN=(\d+)", proc.stdout)
    hi = re.search(r"YMAX=(\d+)", proc.stdout)
    return int(hi.group(1)) - int(lo.group(1)) if lo and hi else 0


def inspect_video(path: Path, expected_seconds: float | None = None, voiced: bool = False, stills_dir: Path | None = None) -> tuple[list[dict], list[str]]:
    """Run every check; returns (checks, stills). A check is {name, ok, detail}."""
    checks: list[dict] = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        add("file_exists", False, path)
        return checks, []
    add("file_exists", True, f"{path.stat().st_size} bytes")
    info = probe(path)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    total = float(info["format"].get("duration", 0))
    add("container_mp4", "mp4" in info["format"]["format_name"], info["format"]["format_name"])
    add("video_codec", v and v["codec_name"] == SPEC["codec"], v and v["codec_name"])
    add("resolution_1080x1920", v and (v["width"], v["height"]) == (SPEC["width"], SPEC["height"]), v and f"{v['width']}x{v['height']}")
    fps = float(Fraction(v["avg_frame_rate"])) if v and v.get("avg_frame_rate", "0/0") != "0/0" else 0
    add("frame_rate", abs(fps - SPEC["fps"]) < 0.1, round(fps, 2))
    add("pixel_format", v and v.get("pix_fmt") == SPEC["pix_fmt"], v and v.get("pix_fmt"))
    add("duration", SPEC["min_seconds"] <= total <= SPEC["max_seconds"] and (expected_seconds is None or abs(total - expected_seconds) <= 1.0),
        f"{total:.2f}s (expected {expected_seconds})")
    add("audio_stream", a and a["codec_name"] == SPEC["audio_codec"] and int(a["sample_rate"]) == SPEC["sample_rate"] and a["channels"] == SPEC["channels"],
        a and f"{a['codec_name']} {a['sample_rate']}Hz {a['channels']}ch")
    add("faststart", faststart(path))
    if voiced and a:
        loud = loudness(path)
        add("loudness_-14_LUFS", abs(loud["integrated_lufs"] - SPEC["lufs"]) <= SPEC["lufs_tolerance"], f"{loud['integrated_lufs']} LUFS")
        add("true_peak_-1_dBTP", loud["true_peak_dbtp"] <= SPEC["max_true_peak"], f"{loud['true_peak_dbtp']} dBTP")
    ratio = black_ratio(path, total)
    add("no_black_frames", ratio <= SPEC["max_black_ratio"], f"{ratio:.0%} black")
    stills: list[str] = []
    if stills_dir and total:
        stills_dir.mkdir(parents=True, exist_ok=True)
        for pct in (10, 50, 90):
            out = stills_dir / f"still_{pct:02d}.png"
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-ss", f"{total * pct / 100:.2f}", "-i", str(path), "-frames:v", "1", str(out)])
            stills.append(str(out))
        contrasts = [still_contrast(Path(s)) for s in stills]
        add("preview_stills_not_blank", all(c >= SPEC["min_still_contrast"] for c in contrasts), f"luma range {contrasts}")
    return checks, stills


class QCAgent(Agent):
    name = "qc"
    requires = "rendered"
    produces = "qc_passed"
    fails_to = "qc_failed"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        require("ffmpeg", "ffprobe")
        art = job["artifacts"]
        expected = sum(t["seconds"] for t in art["narration"])
        voiced = any(t["audio"] for t in art["narration"])
        checks, stills = inspect_video(Path(art["video"]), expected, voiced, ctx.job_dir(job["id"]) / "stills")
        failed = [f"{c['name']} ({c['detail']})" for c in checks if not c["ok"]]
        if failed:
            ctx.store.add_artifacts(job["id"], {"qc": checks, "stills": stills})
            raise GateError("QC failed: " + "; ".join(failed))
        return AgentResult(True, {"qc": checks, "stills": stills}, [f"{len(checks)} QC checks passed"])
