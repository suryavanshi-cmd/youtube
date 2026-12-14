"""Automated checks + review images for the render-qa agent / a human."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .brief import Brief
from .paths import build_dir, ffmpeg_bin, ffprobe_bin, out_video
from .tts import _file_sha256, probe_seconds


def _ff(args: list[str]) -> str:
    return subprocess.run([ffmpeg_bin(), "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def loudness(video: Path) -> float | None:
    err = _ff(["-i", str(video), "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", err)
    return float(m[-1]) if m else None


def stream_info(video: Path) -> dict:
    out = subprocess.check_output([ffprobe_bin(), "-v", "error", "-show_entries",
                                   "stream=codec_type,width,height,r_frame_rate,sample_rate,nb_frames,duration",
                                   "-of", "json", str(video)], text=True)
    return json.loads(out)


def audio_peak_db(wav: Path) -> float | None:
    err = _ff(["-i", str(wav), "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s+(-?\d+(?:\.\d+)?) dB", err)
    return float(m.group(1)) if m else None


def frames(video: Path, timing: dict, qd: Path, wide: bool = False) -> list[Path]:
    qd.mkdir(parents=True, exist_ok=True)
    outs = []
    vf = "scale=960:-2" if wide else "scale=540:-2"
    for sc in timing["scenes"]:
        for tag, frac in (("a", 0.35), ("b", 0.8)):
            t = sc["start"] + sc["seconds"] * frac
            p = qd / f"scene_{sc['index'] + 1:02d}{tag}.jpg"
            subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                            "-frames:v", "1", "-vf", vf, "-q:v", "3", str(p)], check=True)
            outs.append(p)
    return outs


def contact_sheet(imgs: list[Path], out: Path, cols: int = 6, wide: bool = False) -> Path:
    from PIL import Image

    ims = [Image.open(p) for p in imgs]
    w, h = (480, 270) if wide else (270, 480)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), "black")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    sheet.save(out, quality=88)
    return out


def phone_sheet(video: Path, out: Path, every: float = 3.0, cols: int = 6, rows: int = 4) -> Path:
    """Phone test: one frame every `every` s at 360 px wide, tiled. Faces, the main object and the key action must
    read at this size (idea credited to github.com/chaitanya7517/yt-agents QA agent; our own implementation)."""
    vf = f"fps=1/{every:g},scale=360:-2,tile={cols}x{rows}"
    subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-vf", vf,
                    "-frames:v", "1", "-q:v", "3", str(out)], check=True)
    return out


def run(brief: Brief, timing: dict, log=print) -> dict:
    video = out_video(brief.id)
    if not video.exists():
        raise RuntimeError("no final video yet; run assemble")
    qd = build_dir(brief.id) / "qa"
    rep: dict = {"video": str(video), "errors": [], "warnings": []}
    dur = probe_seconds(video)
    rep["seconds"] = round(dur, 2)
    if dur > brief.format.max_seconds + 0.05:
        rep["errors"].append(f"duration {dur:.1f}s > max_seconds {brief.format.max_seconds}. Tighten voiceover or scenes.")
    info = stream_info(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v or (v["width"], v["height"]) != (brief.format.width, brief.format.height):
        rep["errors"].append(f"video stream wrong: {v}")
    else:
        expected_frames = timing.get("total_frames") or round(timing["total"] * brief.format.fps)
        actual_frames = int(v["nb_frames"]) if v.get("nb_frames") and str(v["nb_frames"]).isdigit() else None
        if actual_frames is not None and abs(actual_frames - expected_frames) > 2:
            rep["errors"].append(f"frame count mismatch: got {actual_frames}, expected {expected_frames}")
    if not a:
        rep["errors"].append("no audio stream")
    elif v and v.get("duration") and a.get("duration"):
        av_delta = abs(float(v["duration"]) - float(a["duration"]))
        rep["av_delta_seconds"] = round(av_delta, 4)
        if av_delta > 0.2:
            rep["warnings"].append(f"A/V stream duration delta {av_delta:.2f}s (>0.20s)")
    lufs = loudness(video)
    rep["lufs"] = lufs
    if lufs is not None and not -16.5 <= lufs <= -12.0:
        rep["warnings"].append(f"integrated loudness {lufs} LUFS (target -14)")
    bd = build_dir(brief.id)
    timing_sources = set()
    for sc, s in zip(timing["scenes"], brief.scenes):
        src = sc.get("timing_source", "estimated")
        timing_sources.add(src)
        words = sc.get("words") or []
        prev_start = 0.0
        for wi, w in enumerate(words):
            if w["end"] < w["start"] or w["start"] < prev_start - 0.05 or w["end"] > sc["seconds"] + 0.1:
                rep["errors"].append(f"scene {sc['index'] + 1} word {wi} invalid timing [{w['start']}, {w['end']}]")
                break
            prev_start = w["start"]
        if brief.voice.provider != "none" and sc.get("vo_file"):
            wav_p = bd / sc["vo_file"]
            if wav_p.exists():
                peak = audio_peak_db(wav_p)
                if peak is not None and peak < -55.0:
                    rep["errors"].append(f"scene {sc['index'] + 1} '{s.name}' VO audio appears silent ({peak} dB)")
        if sc.get("grew", 0) > 1.5:
            rep["warnings"].append(f"scene {sc['index'] + 1} '{s.name}' grew {sc['grew']:.1f}s to fit voiceover — shorten its voiceover or raise seconds")
        if sc.get("vo_seconds", 0) and sc["vo_seconds"] / max(0.1, len(s.voiceover.split())) < 0.18:
            rep["warnings"].append(f"scene {sc['index'] + 1}: speech rate looks very fast")
        for c in sc.get("cues") or []:
            fc = sc.get("frame_count") or round(sc["seconds"] * brief.format.fps)
            if not (0 <= c["frame"] < fc and c.get("blender_frame") == 1 + c["frame"]):
                rep["errors"].append(f"scene {sc['index'] + 1} cue '{c.get('id')}' frame out of bounds")
    rep["brief_hash"] = timing.get("fingerprint")
    rep["strategy"] = getattr(brief, "strategy", "")
    rep["platform"] = getattr(brief, "platform", "both")
    rep["title_variants_count"] = len(getattr(brief, "title_variants", []))
    rep["audio_hashes"] = {sc["index"] + 1: sc.get("audio_sha256") for sc in timing["scenes"] if sc.get("audio_sha256")}
    rep["cue_count"] = sum(len(sc.get("cues") or []) for sc in timing["scenes"])
    rep["output_sha256"] = _file_sha256(video)
    rep["timing_sources"] = sorted(timing_sources)
    rep["publishable"] = brief.voice.provider != "none" and "silent" not in timing_sources
    if not rep["publishable"]:
        rep["warnings"].append("silent/preview voice used — not publishable per specs/002-video-done AC-5")
    if "estimated" in timing_sources and brief.voice.provider in ("sarvam", "google", "file"):
        rep["warnings"].append("word timings are estimated; set MX_ALIGNER_URL (Colab WhisperX) for exact sync")
    wide = brief.format.width > brief.format.height
    imgs = frames(video, timing, qd, wide=wide)
    rep["contact_sheet"] = str(contact_sheet(imgs, qd / "contact.jpg", wide=wide))
    rep["frames"] = [str(p) for p in imgs]
    rep["phone_sheet"] = str(phone_sheet(video, qd / "phone.jpg", every=max(3.0, dur / 24)))
    rep["ok"] = not rep["errors"]
    (qd / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep
