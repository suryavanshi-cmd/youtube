"""Ingest every finished render into library/<channel>/<YYYY-MM-DD_HH-MM-SS_IST>__<id>/.

A folder holds everything for one generated video: the final mp4, its audio (final mix + per-scene voice),
thumbnail, YouTube metadata, brief, fact-check, captions, timing and QA sheet, plus metadata.json with
channel, exact timestamp, voice, characters and estimated cost. Files are copied, never moved or deleted.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from . import config, costs, db

UNASSIGNED = "unassigned"


def _safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s).strip("-") or "video"


def folder_name(brief_id: str, mtime: float) -> str:
    stamp = datetime.fromtimestamp(mtime, config.IST).strftime("%Y-%m-%d_%H-%M-%S_IST")
    return f"{stamp}__{_safe(brief_id)}"


def voice_info(brief_id: str) -> dict:
    """Provider, voice and spoken characters from build/<id>/vo/cache.json (written by explainer.tts)."""
    cache = config.BUILD / brief_id / "vo" / "cache.json"
    info = {"provider": None, "voice": None, "chars": 0, "scenes": 0}
    if not cache.exists():
        return info
    try:
        data = json.loads(cache.read_text(encoding="utf-8"))
    except ValueError:
        return info
    providers = set()
    for raw in data.values():
        try:
            entry = json.loads(raw) if isinstance(raw, str) else raw
            if isinstance(entry[0], dict):      # newer: [voice-settings dict, text, ...]
                ev, text = entry[0], entry[1]
            else:                               # older: [provider, voice, rate, pitch, model, text, vo_file]
                ev = {"provider": entry[0], "voice": entry[1]}
                text = max((x for x in entry[2:] if isinstance(x, str)), key=len, default="")
        except (ValueError, IndexError, KeyError, TypeError):
            continue
        providers.add(ev.get("provider"))
        info["voice"] = ev.get("voice")
        info["scenes"] += 1
        if ev.get("provider") not in (None, "none", "file"):
            info["chars"] += len(text)
    if providers:
        info["provider"] = sorted(p for p in providers if p)[0] if len(providers) == 1 else "+".join(sorted(p for p in providers if p))
    return info


def _probe_seconds(mp4: Path) -> float | None:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return float(out) if out else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def _has_audio(mp4: Path) -> bool:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                              "-of", "csv=p=0", str(mp4)], capture_output=True, text=True, timeout=30).stdout.strip()
        return bool(out)
    except (OSError, subprocess.TimeoutExpired):
        return True


def candidates() -> list[dict]:
    """Every mp4 in videos/ (any kind). Pipeline renders have a sibling <id>.json with YouTube metadata."""
    out = []
    if not config.VIDEOS.exists():
        return out
    for mp4 in sorted(config.VIDEOS.glob("*.mp4")):
        st = mp4.stat()
        if st.st_size == 0:
            continue
        meta_p = mp4.with_suffix(".json")
        meta = {}
        if meta_p.exists():
            try:
                meta = json.loads(meta_p.read_text(encoding="utf-8"))
            except ValueError:
                meta = {}
        out.append({"mp4": mp4, "id": mp4.stem, "mtime": st.st_mtime, "size": st.st_size, "meta": meta})
    return out


def _stable(mp4: Path, size: int) -> bool:
    """Skip files still being written: unchanged size and older than 20 s."""
    import time
    st = mp4.stat()
    return st.st_size == size and time.time() - st.st_mtime > 20


def ingest_one(c: dict, force: bool = False) -> str | None:
    mp4, brief_id, meta = c["mp4"], c["id"], c["meta"]
    channel = meta.get("channel") or UNASSIGNED
    folder = folder_name(brief_id, c["mtime"])
    key = f"{channel}/{folder}"
    if not force and db.q("SELECT 1 FROM videos WHERE key=?", (key,)):
        return None
    if not _stable(mp4, c["size"]):
        return None
    dest = config.LIBRARY / channel / folder
    (dest / "audio").mkdir(parents=True, exist_ok=True)

    shutil.copy2(mp4, dest / "video.mp4")
    for src, name in [(mp4.with_suffix(".jpg"), "thumbnail.jpg"), (mp4.with_suffix(".json"), "youtube.json"),
                      (config.EXPLAINERS / brief_id / "brief.json", "brief.json"),
                      (config.EXPLAINERS / brief_id / "factcheck.md", "factcheck.md"),
                      (config.EXPLAINERS / brief_id / "research.md", "research.md"),
                      (config.BUILD / brief_id / "timing.json", "timing.json"),
                      (config.BUILD / brief_id / "qa" / "contact.jpg", "qa_contact.jpg")]:
        if src.exists():
            shutil.copy2(src, dest / name)
    bd = config.BUILD / brief_id
    if bd.exists():
        for ass in list(bd.glob("*.ass"))[:4]:
            shutil.copy2(ass, dest / ass.name)
        vo = bd / "vo"
        if vo.exists():
            (dest / "audio" / "voice").mkdir(exist_ok=True)
            for f in sorted(vo.glob("*")):
                if f.suffix in (".wav", ".mp3") or f.name.endswith(".words.json"):
                    shutil.copy2(f, dest / "audio" / "voice" / f.name)
        for m in list(bd.glob("music*.wav"))[:2]:
            shutil.copy2(m, dest / "audio" / m.name)
    has_audio = _has_audio(mp4)
    if has_audio:  # final mixed soundtrack exactly as heard in the video
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vn", "-c:a", "copy", str(dest / "audio" / "final_mix.m4a")],
                       capture_output=True, timeout=300)

    vi = voice_info(brief_id)
    silent = (not has_audio) or vi["provider"] in (None, "none") or "_draft" in brief_id
    if vi["provider"] is None and has_audio and meta:
        silent = False  # rendered by the pipeline with audio but no cache (e.g. own recording)
    seconds = meta.get("seconds") or _probe_seconds(mp4)
    est = costs.tts_cost_inr(vi["provider"] or "none", vi["chars"])
    created = datetime.fromtimestamp(c["mtime"], config.IST)
    record = {
        "key": key, "brief_id": brief_id, "channel": channel, "channel_name": config.channel_name(channel),
        "created_at": created.isoformat(timespec="seconds"), "title": meta.get("title") or brief_id,
        "description": meta.get("description", ""), "tags": meta.get("tags", []), "category": meta.get("category"),
        "made_for_kids": bool(meta.get("made_for_kids", False)), "seconds": seconds,
        "voice": {"provider": vi["provider"], "voice": vi["voice"], "chars": vi["chars"]},
        "silent_preview": silent, "est_tts_cost_inr": round(est, 2), "source_file": str(mp4.relative_to(config.ROOT)),
        "files": sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()),
    }
    (dest / "metadata.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    db.x("""INSERT OR REPLACE INTO videos(key, brief_id, channel, folder, created_at, source_mtime, title, seconds,
            voice_provider, voice, tts_chars, est_cost_inr, silent, made_for_kids, status, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
         (key, brief_id, channel, str(dest), record["created_at"], c["mtime"], record["title"], seconds,
          vi["provider"], vi["voice"], vi["chars"], record["est_tts_cost_inr"], int(silent), int(record["made_for_kids"]),
          "skipped" if silent else "local", record["created_at"]))
    db.event("ingest", key, f"{record['title']} ({'silent preview' if silent else vi['provider']})")
    return key


def scan() -> list[str]:
    done = []
    for c in candidates():
        try:
            k = ingest_one(c)
            if k:
                done.append(k)
        except Exception as e:  # keep scanning other files
            db.event("error", c["id"], f"ingest failed: {e}")
    return done
