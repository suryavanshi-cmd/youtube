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
import hashlib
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

from .brief import Brief, Scene, Voice
from .paths import ROOT, build_dir, ffmpeg_bin, ffprobe_bin

LANG_CODES = {"mr": "mr-IN", "hi": "hi-IN", "en": "en-IN"}
SAMPLE_RATE = 48000


def _lang_code(language: str) -> str:
    return LANG_CODES.get(language, "mr-IN")


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_text(path: Path, content: str) -> None:
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)


def effective_voice(base: Voice, scene: Scene) -> Voice:
    """Merge per-scene voice_override (e.g. faster urgent hook) over brief.voice."""
    if not scene.voice_override:
        return base
    updates = {k: v for k, v in scene.voice_override.model_dump().items() if v is not None}
    return base.model_copy(update=updates)


def spoken_text_for_scene(brief: Brief, scene: Scene) -> str:
    """Return phonetic TTS text: explicit spoken_voiceover, else pronunciation-expanded voiceover."""
    if scene.spoken_voiceover:
        return scene.spoken_voiceover
    text = scene.voiceover
    if not brief.pronunciation:
        return text
    for term in sorted(brief.pronunciation, key=len, reverse=True):
        spoken = brief.pronunciation[term]
        text = re.sub(rf"(?<!\w){re.escape(term)}(?!\w)", lambda _m, s=spoken: s, text)
    return text


def timing_fingerprint(brief: Brief) -> str:
    """Hash all timing-affecting fields across scenes so stale timing.json is never reused."""
    items = []
    for s in brief.scenes:
        ev = effective_voice(brief.voice, s)
        vo_hash = None
        if ev.provider == "file" and s.vo_file:
            src = (ROOT / s.vo_file) if not Path(s.vo_file).is_absolute() else Path(s.vo_file)
            vo_hash = _file_sha256(src) if src.is_file() else f"missing:{s.vo_file}"
        items.append({
            "display": s.voiceover,
            "spoken": spoken_text_for_scene(brief, s),
            "planned": s.seconds,
            "voice": ev.model_dump(),
            "cues": [c.model_dump() for c in s.cues],
            "vo_file_sha256": vo_hash,
        })
    payload = json.dumps({"fps": brief.format.fps, "scenes": items}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe_seconds(path: Path) -> float:
    out = subprocess.check_output([
        ffprobe_bin(), "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)], text=True)
    return float(out.strip())


def to_wav(src: Path, dst: Path) -> None:
    run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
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


def validate_measured_timings(words: list[dict], max_seconds: float, min_confidence: float = 0.0) -> list[dict]:
    """Strictly validate measured timings (AC-3): fail on non-monotonic, overlapping, out-of-range, or low-confidence."""
    prev_end = 0.0
    for idx, w in enumerate(words):
        st = float(w["start"])
        en = float(w["end"])
        conf = float(w.get("confidence", 1.0))
        if st < -0.02 or en < st or en > max_seconds + 0.15:
            raise ValueError(f"measured word {idx} '{w.get('text', '')}' out of range [{st}, {en}] (max={max_seconds})")
        if st < prev_end - 0.02:
            raise ValueError(f"measured word {idx} '{w.get('text', '')}' overlaps/non-monotonic ({st} < {prev_end})")
        if conf < min_confidence:
            raise ValueError(f"measured word {idx} '{w.get('text', '')}' low confidence {conf:.2f} < {min_confidence:.2f}")
        prev_end = en
    return words


def resolve_cues(scene: Scene, words_with_lead: list[dict], fps: int, frame_count: int) -> list[dict]:
    """Resolve scene.cues to canonical scene-local frame/time shared by HTML & Blender (AC-5)."""
    if not scene.cues:
        return []
    norm = lambda s: re.sub(r"[^\w\u0900-\u097f]", "", str(s)).lower()  # noqa: E731
    out: list[dict] = []
    for cue in scene.cues:
        target = norm(cue.word)
        seen = 0
        hit = None
        for w in words_with_lead:
            if norm(w["text"]) == target:
                seen += 1
                if seen == cue.occurrence:
                    hit = w
                    break
        if hit is None:
            raise ValueError(f"scene '{scene.name}' cue '{cue.id}': '{cue.word}' occurrence {cue.occurrence} not found")
        frame = min(frame_count - 1, max(0, round(float(hit["start"]) * fps)))
        out.append({
            "id": cue.id,
            "word": cue.word,
            "occurrence": cue.occurrence,
            "action": cue.action,
            "sfx": cue.sfx,
            "frame": frame,
            "blender_frame": 1 + frame,
            "t": round(frame / fps, 4),
        })
    return out


def validate_word_timings(words: list[dict], max_seconds: float, strict: bool = False) -> list[dict]:
    """Ensure word timestamps are monotonic, non-negative, and bounded within scene duration."""
    if not words:
        return []
    out: list[dict] = []
    prev_start = 0.0
    for idx, w in enumerate(words):
        st = float(w["start"])
        en = float(w["end"])
        if strict and (st < -0.02 or en > max_seconds + 0.15 or en < st - 0.02 or st < prev_start - 0.05):
            raise ValueError(f"word {idx} '{w.get('text', '')}' has invalid timing [{st}, {en}] (prev_start={prev_start}, max={max_seconds})")
        st = max(prev_start, min(st, max_seconds))
        en = max(st + 0.01, min(en, max_seconds))
        out.append({"text": w["text"], "start": round(st, 3), "end": round(en, 3)})
        prev_start = st
    return out


def map_spoken_to_display(display_text: str, spoken_text: str, spoken_words: list[dict], seconds: float) -> list[dict]:
    """Align spoken-word boundaries back onto clean display_captions tokens."""
    if spoken_text == display_text:
        return validate_word_timings(align_to_text(display_text, spoken_words, seconds), seconds)
    if not spoken_words:
        return estimate_words(display_text, seconds)
    aligned_spoken = validate_word_timings(align_to_text(spoken_text, spoken_words, seconds), seconds)
    disp_tokens = display_text.split()
    if len(disp_tokens) == len(aligned_spoken):
        return [{**w, "text": dt} for dt, w in zip(disp_tokens, aligned_spoken)]
    # Proportional cumulative-grapheme projection from aligned spoken span onto display tokens
    sp_start = aligned_spoken[0]["start"]
    sp_end = max(sp_start + 0.05, aligned_spoken[-1]["end"])
    weights = [graphemes(t) + 1.2 for t in disp_tokens]
    tot = sum(weights) or 1.0
    t, out = sp_start, []
    span = sp_end - sp_start
    for dt, k in zip(disp_tokens, weights):
        d = span * k / tot
        out.append({"text": dt, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return validate_word_timings(out, seconds)


def forced_align(wav: Path, spoken_text: str, lang: str = "mr") -> list[dict]:
    """Optional local TelegramMessenger/TinyASR or remote WhisperX forced-alignment client.

    Priority:
      1. MX_ALIGNER=off -> disabled.
      2. MX_ALIGNER=tinyasr -> local TelegramMessenger/TinyASR (`explainer.tinyasr_align`).
      3. MX_ALIGNER_URL set -> HTTP WhisperX aligner.
      4. Auto-detect local TinyASR if installed.
    """
    mode = os.environ.get("MX_ALIGNER", "").strip().lower()
    if mode == "off":
        return []
    if mode == "tinyasr":
        from . import tinyasr_align
        return tinyasr_align.align_wav(wav, spoken_text, lang)
    url = os.environ.get("MX_ALIGNER_URL", "").strip()
    if url:
        body = {
            "audio_base64": base64.b64encode(wav.read_bytes()).decode("ascii"),
            "text": spoken_text,
            "language": lang,
        }
        data = _post_json(url, body, {})
        words = data.get("words") or []
        return [{"text": str(w["text"]), "start": float(w["start"]), "end": float(w["end"])} for w in words]
    from . import tinyasr_align
    return tinyasr_align.align_wav(wav, spoken_text, lang)
async def _edge(text: str, voice: str, rate: str, pitch: str, mp3: Path) -> list[dict]:
    import edge_tts

    # aiohttp ignores HTTPS_PROXY, so pass the environment's proxy explicitly (behind corporate/sandbox proxies).
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    try:
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    except TypeError:  # edge-tts < 7
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy)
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


def _sanitize_url(url: str) -> str:
    return re.sub(r"([?&](?:key|api_key)=)[^&\s]+", r"\1REDACTED", url, flags=re.IGNORECASE)


def _post_json(url: str, body: dict, headers: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{_sanitize_url(url)} -> HTTP {e.code}: {e.read()[:400].decode('utf-8', 'replace')}") from e


# ------------------------------------------------------------------ providers
def _split_chunks(text: str, limit: int = 480) -> list[str]:
    text = text.strip()
    if len(text) <= limit:
        return [text]
    parts = re.split(r"(?<=[।.?!])\s+", text)
    chunks, cur = [], ""
    for p in parts:
        if cur and len(cur) + 1 + len(p) > limit:
            chunks.append(cur)
            cur = p
        else:
            cur = f"{cur} {p}".strip() if cur else p
    if cur:
        chunks.append(cur)
    return chunks or [text]


def sarvam(text: str, v, wav: Path, lang: str = "mr-IN") -> list[dict]:
    """Sarvam AI Bulbul (REST). Returns no word timings; pair with MX_ALIGNER_URL or estimate_words."""
    key = os.environ.get("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("SARVAM_API_KEY not set (get one at https://dashboard.sarvam.ai)")
    chunks = _split_chunks(text, limit=480)
    part_wavs: list[Path] = []
    for idx, chunk in enumerate(chunks):
        body: dict = {
            "text": chunk,
            "target_language_code": lang,
            "speaker": v.voice.lower(),
            "model": v.model or "bulbul:v3",
            "speech_sample_rate": SAMPLE_RATE,
            "pace": _rate_to_pace(v.rate),
            "enable_preprocessing": getattr(v, "enable_preprocessing", True),
        }
        if getattr(v, "temperature", None) is not None:
            body["temperature"] = v.temperature
        if getattr(v, "loudness", None) is not None:
            body["loudness"] = v.loudness
        data = _post_json("https://api.sarvam.ai/text-to-speech", body, {"api-subscription-key": key})
        audios = data.get("audios") or []
        if not audios:
            raise RuntimeError(f"Sarvam returned no audio: {str(data)[:300]}")
        raw = wav.with_suffix(f".src{idx}.wav")
        raw.write_bytes(b"".join(base64.b64decode(a) for a in audios[:1]))
        part = wav.with_suffix(f".part{idx}.wav") if len(chunks) > 1 else wav
        to_wav(raw, part)
        raw.unlink(missing_ok=True)
        part_wavs.append(part)
    if len(part_wavs) > 1:
        lst = wav.with_suffix(".concat.txt")
        lst.write_text("".join(f"file '{p.name}'\n" for p in part_wavs), encoding="utf-8")
        run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(wav)])
        lst.unlink(missing_ok=True)
        for p in part_wavs:
            p.unlink(missing_ok=True)
    return []


def _gcloud_adc_auth(project_override: str | None = None) -> tuple[str, str | None] | None:
    """Return (bearer_token, quota_project) from env or `gcloud auth application-default`."""
    tok = os.environ.get("GOOGLE_TTS_ACCESS_TOKEN", "").strip()
    if not tok and shutil.which("gcloud"):
        res = subprocess.run(["gcloud", "auth", "application-default", "print-access-token"],
                             capture_output=True, text=True, timeout=15)
        if res.returncode == 0 and res.stdout.strip():
            tok = res.stdout.strip()
    if not tok:
        return None
    proj = (
        (project_override or "").strip()
        or os.environ.get("GOOGLE_TTS_PROJECT", "").strip()
        or os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    )
    if not proj and shutil.which("gcloud"):
        res = subprocess.run(["gcloud", "config", "get-value", "project"], capture_output=True, text=True, timeout=10)
        val = res.stdout.strip()
        if res.returncode == 0 and val and val != "(unset)":
            proj = val
    return tok, (proj or None)


def _google_voice_lang(voice_name: str, fallback: str) -> str:
    m = re.match(r"^([a-z]{2}-[A-Z]{2})-", (voice_name or "").strip())
    return m.group(1) if m else fallback


def google(text: str, v, wav: Path, lang: str = "mr-IN") -> list[dict]:
    """Google Cloud TTS (Chirp 3 HD Marathi voices) via API key or gcloud ADC Bearer auth."""
    key = os.environ.get("GOOGLE_TTS_API_KEY")
    headers: dict[str, str] = {}
    if key:
        url = f"https://texttospeech.googleapis.com/v1/text:synthesize?key={key}"
    else:
        adc = _gcloud_adc_auth(getattr(v, "project", None))
        if not adc:
            raise RuntimeError(
                "Google TTS credentials not found: set GOOGLE_TTS_API_KEY or run `gcloud auth application-default login`"
            )
        tok, proj = adc
        url = "https://texttospeech.googleapis.com/v1/text:synthesize"
        headers["Authorization"] = f"Bearer {tok}"
        if proj:
            headers["x-goog-user-project"] = proj

    voice_lang = _google_voice_lang(v.voice, lang)
    chunks = _split_chunks(text, limit=1200)
    part_wavs: list[Path] = []
    for idx, chunk in enumerate(chunks):
        body = {
            "input": {"text": chunk},
            "voice": {"languageCode": voice_lang, "name": v.voice},
            "audioConfig": {
                "audioEncoding": "LINEAR16",
                "sampleRateHertz": 24000,
                "speakingRate": _rate_to_pace(v.rate),
            },
        }
        try:
            data = _post_json(url, body, headers)
        except RuntimeError as e:
            if key and idx == 0 and any(tok in str(e) for tok in ("HTTP 403", "ACCESS_DENIED", "API_KEY_INVALID", "SERVICE_DISABLED")):
                adc = _gcloud_adc_auth(getattr(v, "project", None))
                if not adc:
                    raise
                tok, proj = adc
                url = "https://texttospeech.googleapis.com/v1/text:synthesize"
                headers = {"Authorization": f"Bearer {tok}"}
                if proj:
                    headers["x-goog-user-project"] = proj
                key = ""
                data = _post_json(url, body, headers)
            else:
                raise
        raw = wav.with_suffix(f".src{idx}.wav")
        raw.write_bytes(base64.b64decode(data["audioContent"]))
        part = wav.with_suffix(f".part{idx}.wav") if len(chunks) > 1 else wav
        to_wav(raw, part)
        raw.unlink(missing_ok=True)
        part_wavs.append(part)
    if len(part_wavs) > 1:
        lst = wav.with_suffix(".concat.txt")
        lst.write_text("".join(f"file '{p.name}'\n" for p in part_wavs), encoding="utf-8")
        run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(wav)])
        lst.unlink(missing_ok=True)
        for p in part_wavs:
            p.unlink(missing_ok=True)
    return []


def silent(text: str, wav: Path) -> float:
    secs = sum(graphemes(w) + 1.2 for w in text.split()) / 13.5 + 0.2
    run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
         "anullsrc=r=48000:cl=mono", "-t", f"{secs:.3f}", "-c:a", "pcm_s16le", str(wav)])
    return secs


# ------------------------------------------------------------------ main step
def synthesize(brief: Brief, only: set[int] | None = None, log=print) -> dict:
    ff = ffmpeg_bin()
    if not (shutil.which(ff) or Path(ff).is_file()):
        raise RuntimeError("ffmpeg not found")
    bd = build_dir(brief.id)
    vod = bd / "vo"
    vod.mkdir(parents=True, exist_ok=True)
    cache_path = bd / "vo" / "cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    fps = brief.format.fps
    lang_code = _lang_code(brief.language)
    aligner_url = os.environ.get("MX_ALIGNER_URL", "").strip()
    aligner_mode = os.environ.get("MX_ALIGNER", "").strip().lower()
    scenes, t, acc_frames = [], 0.0, 0
    for i, s in enumerate(brief.scenes):
        ev = effective_voice(brief.voice, s)
        spoken_text = spoken_text_for_scene(brief, s)
        wav = vod / f"{i + 1:02d}.wav"
        words_path = vod / f"{i + 1:02d}.words.json"
        vo_src_hash = None
        if ev.provider == "file":
            if not s.vo_file:
                raise RuntimeError(f"scene {i + 1}: vo_file required for provider 'file'")
            src = (ROOT / s.vo_file) if not Path(s.vo_file).is_absolute() else Path(s.vo_file)
            vo_src_hash = _file_sha256(src) if src.is_file() else None
        key = json.dumps([ev.model_dump(), s.voiceover, spoken_text, s.vo_file, vo_src_hash, bool(aligner_url), aligner_mode], ensure_ascii=False)
        fresh = cache.get(str(i)) == key and wav.exists() and words_path.exists()
        if (only is None or i in only) and not fresh:
            log(f"  [vo] {i + 1:02d} {s.name} ({ev.provider})")
            raw_words: list[dict] = []
            timing_source = "estimated"
            if ev.provider == "none":
                silent(spoken_text, wav)
                timing_source = "silent"
            elif ev.provider == "file":
                src = (ROOT / s.vo_file) if not Path(s.vo_file).is_absolute() else Path(s.vo_file)
                to_wav(src, wav)
            elif ev.provider == "sarvam":
                sarvam(spoken_text, ev, wav, lang=lang_code)
            elif ev.provider == "google":
                google(spoken_text, ev, wav, lang=lang_code)
            else:
                mp3 = vod / f"{i + 1:02d}.mp3"
                raw_words = edge(spoken_text, ev, mp3) if ev.provider == "edge" else elevenlabs(spoken_text, ev, mp3)
                to_wav(mp3, wav)
                if raw_words:
                    timing_source = "provider"
            secs = probe_seconds(wav)
            if not raw_words and ev.provider != "none":
                raw_words = forced_align(wav, spoken_text, brief.language)
                if raw_words:
                    timing_source = "forced_aligned"
            words = map_spoken_to_display(s.voiceover, spoken_text, raw_words, secs) if raw_words else estimate_words(s.voiceover, secs)
            _atomic_write_text(words_path, json.dumps({"timing_source": timing_source, "words": words}, ensure_ascii=False, indent=1))
            cache[str(i)] = key
        if not wav.exists():
            raise RuntimeError(f"missing voiceover for scene {i + 1}; run the voice step for all scenes")
        secs = probe_seconds(wav)
        loaded_w = json.loads(words_path.read_text(encoding="utf-8"))
        if isinstance(loaded_w, list):  # backward compatible with old words.json format
            words, timing_source = loaded_w, ("silent" if ev.provider == "none" else "estimated")
        else:
            words, timing_source = loaded_w["words"], loaded_w.get("timing_source", "estimated")
        need = ev.lead + secs + ev.tail
        frame_count = max(math.ceil(s.seconds * fps - 1e-6), math.ceil(need * fps - 1e-6))
        dur = frame_count / fps
        words_with_lead = [{**w, "start": round(w["start"] + ev.lead, 3), "end": round(w["end"] + ev.lead, 3)} for w in words]
        cues = resolve_cues(s, words_with_lead, fps, frame_count)
        scenes.append({
            "index": i, "name": s.name, "start": round(t, 4), "seconds": round(dur, 4),
            "start_frame": acc_frames, "frame_count": frame_count, "end_frame": acc_frames + frame_count,
            "vo_file": str(wav.relative_to(bd)), "vo_seconds": round(secs, 3), "vo_offset": ev.lead,
            "timing_source": timing_source,
            "audio_sha256": _file_sha256(wav),
            "words": words_with_lead,
            "cues": cues,
            "grew": round(dur - s.seconds, 3),
        })
        acc_frames += frame_count
        t = acc_frames / fps
    _atomic_write_text(cache_path, json.dumps(cache, ensure_ascii=False))
    timing = {
        "version": 2,
        "id": brief.id,
        "fingerprint": timing_fingerprint(brief),
        "fps": fps,
        "sample_rate": SAMPLE_RATE,
        "total": round(t, 3),
        "total_frames": acc_frames,
        "scenes": scenes,
    }
    _atomic_write_text(bd / "timing.json", json.dumps(timing, ensure_ascii=False, indent=1))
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
    if tm.get("fps") != brief.format.fps or tm.get("fingerprint") != timing_fingerprint(brief):
        return None
    return tm


def samples(brief: Brief, provider: str, voices: list[str], scene: int = 0, log=print) -> list[Path]:
    """Render one scene's line in several voices so you can pick by ear."""
    out_dir = build_dir(brief.id) / "voice-samples"
    out_dir.mkdir(exist_ok=True)
    text = spoken_text_for_scene(brief, brief.scenes[scene])
    lang_code = _lang_code(brief.language)
    outs = []
    for name in voices:
        v = brief.voice.model_copy(update={"provider": provider, "voice": name})
        wav = out_dir / f"{provider}-{name}.wav"
        log(f"  [sample] {provider}:{name}")
        if provider == "sarvam":
            sarvam(text, v, wav, lang=lang_code)
        elif provider == "google":
            google(text, v, wav, lang=lang_code)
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
