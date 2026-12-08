"""Marathi voiceover + scene timing.

Providers (most natural Marathi first):
  sarvam      Sarvam AI Bulbul — built for Indian languages. SARVAM_API_KEY; voice: shubh, manan, shreya, ishita
  google      Google Cloud Chirp 3 HD. GOOGLE_TTS_API_KEY; voice: mr-IN-Chirp3-HD-Charon (etc.)
  edge        free Microsoft neural voices: mr-IN-AarohiNeural (F), mr-IN-ManoharNeural (M)
  elevenlabs  ELEVENLABS_API_KEY + voice.voice = voice_id (model eleven_v3 speaks Marathi)
  file        your own recordings: scenes[i].vo_file
  none        silent placeholder with estimated length (offline dry runs)

Writes build/<id>/vo/NN.wav and build/<id>/timing.json. Scene length becomes
max(planned seconds, lead + VO + tail), snapped to whole frames.
"""
from __future__ import annotations

import asyncio
import base64
import json
import math
import os
import re
import shutil
import subprocess
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

from .brief import Brief
from .paths import ROOT, build_dir


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe_seconds(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)], text=True)
    return float(out.strip())


def to_wav(src: Path, dst: Path) -> None:
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
         "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst)])


def graphemes(word: str) -> int:
    """Rough spoken-length weight: base letters, ignoring Devanagari combining marks."""
    return max(1, sum(1 for ch in word if not unicodedata.combining(ch) and unicodedata.category(ch)[0] in "LN"))


def estimate_words(text: str, seconds: float, start: float = 0.0) -> list[dict]:
    words = text.split()
    weights = [graphemes(w) + 1.2 for w in words]
    tot = sum(weights) or 1
    t, out = start, []
    for w, k in zip(words, weights):
        d = seconds * k / tot
        out.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


def align_to_text(text: str, spoken: list[dict], seconds: float) -> list[dict]:
    """Map provider word timings back onto the script's own words (keeps punctuation)."""
    words = text.split()
    if not spoken or len(spoken) < max(1, len(words) // 2):
        return estimate_words(text, seconds)
    norm = lambda s: re.sub(r"[^\wऀ-ॿ]", "", s)  # noqa: E731
    out, j = [], 0
    for w in words:
        key = norm(w)
        hit = None
        for k in range(j, min(j + 4, len(spoken))):
            if norm(spoken[k]["text"]) and (norm(spoken[k]["text"]) in key or key in norm(spoken[k]["text"])):
                hit = k
                break
        if hit is not None:
            out.append({"text": w, "start": spoken[hit]["start"], "end": spoken[hit]["end"]})
            j = hit + 1
        else:
            out.append({"text": w, "start": None, "end": None})
    # fill runs of unmatched words evenly between their known neighbours
    i = 0
    while i < len(out):
        if out[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < len(out) and out[j]["start"] is None:
            j += 1
        a = out[i - 1]["end"] if i > 0 else 0.0
        b = out[j]["start"] if j < len(out) else seconds
        step = max(0.05, (b - a) / (j - i))
        for k in range(i, j):
            out[k]["start"], out[k]["end"] = round(a + (k - i) * step, 3), round(a + (k - i + 1) * step, 3)
        i = j
    return out


# ------------------------------------------------------------------ providers
async def _edge(text: str, voice: str, rate: str, pitch: str, mp3: Path) -> list[dict]:
    import edge_tts

    try:
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError:  # edge-tts < 7
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    words = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                words.append({"text": ch["text"], "start": round(s, 3), "end": round(s + ch["duration"] / 1e7, 3)})
    return words


def edge(text: str, v, mp3: Path) -> list[dict]:
    for attempt in range(3):
        try:
            return asyncio.run(_edge(text, v.voice, v.rate, v.pitch, mp3))
        except Exception as e:  # noqa: BLE001 — network flakiness
            if attempt == 2:
                raise RuntimeError(f"edge-tts failed ({e}). Check internet, or set voice.provider") from e
    return []


def elevenlabs(text: str, v, mp3: Path) -> list[dict]:
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY not set")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{v.voice}/with-timestamps?output_format=mp3_44100_128"
    body = json.dumps({"text": text, "model_id": v.model or "eleven_v3"}).encode()
    req = urllib.request.Request(url, data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    mp3.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data.get("alignment") or {}
    chars, st, en = al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])
    words, cur = [], None
    for ch, a, b in zip(chars, st, en):
        if ch.isspace():
            if cur:
                words.append(cur)
            cur = None
        elif cur is None:
            cur = {"text": ch, "start": a, "end": b}
        else:
            cur["text"] += ch
            cur["end"] = b
    if cur:
        words.append(cur)
    return words


def _rate_to_pace(rate: str) -> float:
    m = re.fullmatch(r"([+-]?\d+)%", (rate or "").strip())
    return round(min(2.0, max(0.5, 1 + int(m.group(1)) / 100)), 2) if m else 1.0


def _post_json(url: str, body: dict, headers: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{url} -> HTTP {e.code}: {e.read()[:400].decode('utf-8', 'replace')}") from e


def sarvam(text: str, v, wav: Path) -> list[dict]:
    """Sarvam AI Bulbul (REST). Returns no word timings; captions are estimated from the audio length."""
    key = os.environ.get("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("SARVAM_API_KEY not set (get one at https://dashboard.sarvam.ai)")
    body = {"text": text, "target_language_code": "mr-IN", "speaker": v.voice.lower(),
            "model": v.model or "bulbul:v3", "speech_sample_rate": 48000, "pace": _rate_to_pace(v.rate)}
    data = _post_json("https://api.sarvam.ai/text-to-speech", body, {"api-subscription-key": key})
    audios = data.get("audios") or []
    if not audios:
        raise RuntimeError(f"Sarvam returned no audio: {str(data)[:300]}")
    raw = wav.with_suffix(".src.wav")
    raw.write_bytes(b"".join(base64.b64decode(a) for a in audios[:1]))
    to_wav(raw, wav)
    return []


def google(text: str, v, wav: Path) -> list[dict]:
    """Google Cloud TTS (Chirp 3 HD Marathi voices) via REST + API key."""
    key = os.environ.get("GOOGLE_TTS_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_TTS_API_KEY not set (Google Cloud console -> APIs -> Text-to-Speech)")
    body = {"input": {"text": text}, "voice": {"languageCode": "mr-IN", "name": v.voice},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 48000, "speakingRate": _rate_to_pace(v.rate)}}
    data = _post_json(f"https://texttospeech.googleapis.com/v1/text:synthesize?key={key}", body, {})
    raw = wav.with_suffix(".src.wav")
    raw.write_bytes(base64.b64decode(data["audioContent"]))
    to_wav(raw, wav)
    return []


def silent(text: str, wav: Path) -> float:
    secs = sum(graphemes(w) + 1.2 for w in text.split()) / 13.5 + 0.2
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
         "anullsrc=r=48000:cl=mono", "-t", f"{secs:.3f}", "-c:a", "pcm_s16le", str(wav)])
    return secs


# ------------------------------------------------------------------ main step
def synthesize(brief: Brief, only: set[int] | None = None, log=print) -> dict:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found")
    bd = build_dir(brief.id)
    vod = bd / "vo"
    vod.mkdir(exist_ok=True)
    cache_path = bd / "vo" / "cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    v = brief.voice
    fps = brief.format.fps
    scenes, t = [], 0.0
    for i, s in enumerate(brief.scenes):
        wav = vod / f"{i + 1:02d}.wav"
        key = json.dumps([v.provider, v.voice, v.rate, v.pitch, v.model, s.voiceover, s.vo_file], ensure_ascii=False)
        fresh = cache.get(str(i)) == key and wav.exists() and (vod / f"{i + 1:02d}.words.json").exists()
        if (only is None or i in only) and not fresh:
            log(f"  [vo] {i + 1:02d} {s.name} ({v.provider})")
            raw_words: list[dict] = []
            if v.provider == "none":
                silent(s.voiceover, wav)
            elif v.provider == "file":
                src = (ROOT / s.vo_file) if not Path(s.vo_file).is_absolute() else Path(s.vo_file)
                to_wav(src, wav)
            elif v.provider == "sarvam":
                sarvam(s.voiceover, v, wav)
            elif v.provider == "google":
                google(s.voiceover, v, wav)
            else:
                mp3 = vod / f"{i + 1:02d}.mp3"
                raw_words = edge(s.voiceover, v, mp3) if v.provider == "edge" else elevenlabs(s.voiceover, v, mp3)
                to_wav(mp3, wav)
            secs = probe_seconds(wav)
            words = align_to_text(s.voiceover, raw_words, secs) if raw_words else estimate_words(s.voiceover, secs)
            (vod / f"{i + 1:02d}.words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
            cache[str(i)] = key
        if not wav.exists():
            raise RuntimeError(f"missing voiceover for scene {i + 1}; run the voice step for all scenes")
        secs = probe_seconds(wav)
        words = json.loads((vod / f"{i + 1:02d}.words.json").read_text(encoding="utf-8"))
        need = v.lead + secs + v.tail
        dur = max(s.seconds, need)
        dur = math.ceil(dur * fps - 1e-6) / fps
        scenes.append({
            "index": i, "name": s.name, "start": round(t, 4), "seconds": round(dur, 4),
            "vo_file": str(wav.relative_to(bd)), "vo_seconds": round(secs, 3), "vo_offset": v.lead,
            "words": [{**w, "start": round(w["start"] + v.lead, 3), "end": round(w["end"] + v.lead, 3)} for w in words],
            "grew": round(dur - s.seconds, 3),
        })
        t += dur
    cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    timing = {"id": brief.id, "fps": fps, "total": round(t, 3), "scenes": scenes}
    (bd / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    return timing


def planned_timing(brief: Brief) -> dict:
    """Timing without TTS (visual-only previews)."""
    fps, t, sc = brief.format.fps, 0.0, []
    for i, s in enumerate(brief.scenes):
        d = math.ceil(s.seconds * fps) / fps
        sc.append({"index": i, "name": s.name, "start": t, "seconds": d, "words": [], "vo_offset": 0, "vo_seconds": 0})
        t += d
    return {"id": brief.id, "fps": fps, "total": t, "scenes": sc}


def load_timing(brief: Brief) -> dict | None:
    p = build_dir(brief.id) / "timing.json"
    if not p.exists():
        return None
    tm = json.loads(p.read_text(encoding="utf-8"))
    if len(tm.get("scenes", [])) != len(brief.scenes):
        return None
    return tm


def samples(brief: Brief, provider: str, voices: list[str], scene: int = 0, log=print) -> list[Path]:
    """Render one scene's line in several voices so you can pick by ear."""
    out_dir = build_dir(brief.id) / "voice-samples"
    out_dir.mkdir(exist_ok=True)
    text = brief.scenes[scene].voiceover
    outs = []
    for name in voices:
        v = brief.voice.model_copy(update={"provider": provider, "voice": name})
        wav = out_dir / f"{provider}-{name}.wav"
        log(f"  [sample] {provider}:{name}")
        if provider == "sarvam":
            sarvam(text, v, wav)
        elif provider == "google":
            google(text, v, wav)
        elif provider == "edge":
            mp3 = wav.with_suffix(".mp3")
            edge(text, v, mp3)
            to_wav(mp3, wav)
        elif provider == "elevenlabs":
            mp3 = wav.with_suffix(".mp3")
            elevenlabs(text, v, mp3)
            to_wav(mp3, wav)
        outs.append(wav)
    return outs
