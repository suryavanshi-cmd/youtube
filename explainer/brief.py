"""Explainer brief schema (v2).

A brief is the single source of truth for one video: script, scenes, visuals,
voice, music and upload metadata. Agents write it; every pipeline step reads it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

from .paths import ROOT

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


class Format(BaseModel):
    width: int = 1080
    height: int = 1920
    fps: int = 30
    max_seconds: float = 60.0

    @field_validator("fps")
    @classmethod
    def _fps(cls, v: int) -> int:
        if v not in (24, 25, 30, 60):
            raise ValueError("fps must be 24, 25, 30 or 60")
        return v


class Voice(BaseModel):
    provider: Literal["sarvam", "google", "edge", "elevenlabs", "file", "none"] = "edge"
    # sarvam: shubh | manan (male), shreya | ishita (female)   — SARVAM_API_KEY
    # google: mr-IN-Chirp3-HD-<Name> e.g. mr-IN-Chirp3-HD-Aoede — GOOGLE_TTS_API_KEY or gcloud ADC
    # edge:   mr-IN-AarohiNeural | mr-IN-ManoharNeural (free)
    voice: str = "mr-IN-AarohiNeural"
    rate: str = "+6%"
    pitch: str = "+0Hz"
    model: str = ""  # sarvam: bulbul:v3 (default) | bulbul:v4-flash ; elevenlabs: eleven_v3
    project: str | None = None  # optional GCP quota project for Google Cloud TTS ADC
    temperature: float | None = Field(default=None, ge=0.01, le=2.0)  # sarvam expressiveness
    loudness: float | None = Field(default=None, ge=0.5, le=2.0)  # sarvam output gain
    enable_preprocessing: bool = True  # sarvam number/date/acronym normalization
    lead: float = 0.15  # silence before VO in each scene
    tail: float = 0.35  # breathing room after VO before the cut


class SceneVoiceOverride(BaseModel):
    """Per-scene prosody or speaker override (e.g., faster urgent hook, slower climax)."""
    provider: Literal["sarvam", "google", "edge", "elevenlabs", "file", "none"] | None = None
    voice: str | None = None
    rate: str | None = None
    pitch: str | None = None
    model: str | None = None
    temperature: float | None = Field(default=None, ge=0.01, le=2.0)
    loudness: float | None = Field(default=None, ge=0.5, le=2.0)
    lead: float | None = Field(default=None, ge=0.0, le=2.0)
    tail: float | None = Field(default=None, ge=0.0, le=3.0)


class Music(BaseModel):
    source: Literal["procedural", "file", "none"] = "procedural"
    file: str | None = None  # licensed track when source == "file"
    bpm: int = 120
    key: Literal["A minor", "C minor", "D minor", "E minor", "G major", "C major"] = "A minor"
    mood: Literal["pulse", "calm", "epic", "playful", "lofi"] = "pulse"  # lofi = swung jazzy bed + vinyl (archive style)
    volume: float = Field(0.32, ge=0.0, le=1.0)
    duck: bool = True


# Camera that new portrait cartoon briefs start with (`explainer new`, factory). Existing briefs keep {} (no camera).
NEW_BRIEF_CAMERA: dict = {"fill": True, "zoom": 1.08, "max_scale": 2.4, "host_scale": 0.62}


class Fx(BaseModel):
    """Opt-in motion-graphics polish drawn by html/runtime.js (neon + cartoon; archive keeps its own look).
    Every effect is a pure function of the global time, so renders stay reproducible.
    enabled: master switch (default off keeps old briefs pixel-identical).
    three: Three.js WebGL 3D shape backdrop (falls back to 2D glow if WebGL is unavailable).
    hook_punch: first-second opener on scene 1: zoom punch, flash, speed lines, camera shake.
    intensity: 0.3 (subtle) .. 1.5 (loud)."""
    enabled: bool = False
    three: bool = True
    hook_punch: bool = True
    intensity: float = Field(default=1.0, ge=0.3, le=1.5)


class Theme(BaseModel):
    style: Literal["neon", "cartoon", "archive", "epic"] = "neon"  # cartoon = white paper, ink outlines, hand-drawn wobble;
    # epic = full-bleed cinematic 2D illustration (template paints the frame, no chrome/transition; epic_story)
    # archive = paper/void canvases, 3 colours, 12fps boil, grain, hard cuts (docs/styles/ARCHIVE_STYLE.md)
    ink: str = "#1D1D24"  # outline / text colour in cartoon style
    bg: str = "#05070D"
    primary: str = "#00D4FF"
    accent: str = "#FF6B00"
    good: str = "#3DFFA2"
    text: str = "#F4F6FB"
    muted: str = "#7C8BA6"
    grid: bool = True
    # opt-in camera (runtime.js cameraFor): {"fill": true, "zoom": 1.08, "host_scale": 0.6, "max_scale": 2.4}
    # scene params.camera overrides it (False/{"fill": false} turns it off for one scene)
    camera: dict = {}
    fx: Fx = Field(default_factory=Fx)

    @model_validator(mode="after")
    def _hex(self) -> "Theme":
        for k in ("bg", "primary", "accent", "good", "text", "muted", "ink"):
            if not HEX.match(getattr(self, k)):
                raise ValueError(f"theme.{k} must be #RRGGBB")
        return self


class Host(BaseModel):
    """Cartoon presenter drawn in code (original character). Scene params.host overrides per scene:
    {"mode": "corner"|"half"|"full"|"off", "pose": "explain"|"talk"|"point"|"wow"|"think"|"wave"|"thumbs", "say": "bubble text",
    "points": [[t, x, y], ...]}  (half = big waist-up presenter that explains with hands)"""
    enabled: bool = False
    name: str = "Gappu"
    skin: str = "#C68B59"
    hair: str = "#22201F"
    shirt: str = "#2F6BFF"
    pants: str = "#2B2D42"
    side: Literal["left", "right"] = "left"
    mode: Literal["corner", "half", "full", "off"] = "corner"
    look: Literal["flat", "shaded", "video"] = "flat"  # shaded = soft light, gradients, iris, nose; video = draw nothing, keep the stage space for a composited real presenter
    backdrop: Literal["none", "circle"] = "none"  # circle = round colour badge behind the presenter
    backdrop_color: str = "#FFD43B"

    @model_validator(mode="after")
    def _hex(self) -> "Host":
        for k in ("skin", "hair", "shirt", "pants", "backdrop_color"):
            if not HEX.match(getattr(self, k)):
                raise ValueError(f"host.{k} must be #RRGGBB")
        return self


class Captions(BaseModel):
    enabled: bool = True
    max_chars: int = 22  # per caption chunk (graphemes, approx)
    karaoke: bool = True
    ost: bool = True  # on-screen headline per scene


class Cue(BaseModel):
    """Semantic animation cue anchored to a specific word occurrence in the scene."""
    id: str
    word: str
    occurrence: int = Field(default=1, ge=1)
    action: str = "highlight"
    sfx: Literal["pop", "tick", "whoosh", "ding", "buzz", "key", "scribble", "paper", "shutter", "thud"] | None = None


class Scene(BaseModel):
    name: str
    engine: Literal["html", "blender", "manim"] = "html"  # manim: Pango shapes Devanagari
    template: str
    seconds: float = Field(ge=2.0, le=45.0)  # minimum; grows to fit VO
    ost: str = ""  # on-screen headline (short; English tech terms allowed)
    voiceover: str  # display caption text (clean Marathi + Latin terms/numbers)
    spoken_voiceover: str | None = None  # optional TTS phonetic script (e.g. सीपीयू, दोन हजार सव्वीस)
    voice_override: SceneVoiceOverride | None = None
    cues: list[Cue] = Field(default_factory=list)
    params: dict[str, Any] = Field(default_factory=dict)
    vo_file: str | None = None  # pre-recorded clip when voice.provider == "file"

    @field_validator("cues")
    @classmethod
    def _unique_cues(cls, v: list[Cue]) -> list[Cue]:
        ids = [c.id for c in v]
        if len(ids) != len(set(ids)):
            raise ValueError("cue ids within a scene must be unique")
        return v

    @field_validator("ost")
    @classmethod
    def _ost(cls, v: str) -> str:
        if len(v) > 60:
            raise ValueError("ost longer than 60 chars; it is a headline, not a sentence")
        return v

    @field_validator("voiceover")
    @classmethod
    def _vo(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("voiceover is empty")
        if len(v) > 320:
            raise ValueError("voiceover longer than 320 chars; split the scene")
        return v.strip()

    @field_validator("spoken_voiceover")
    @classmethod
    def _spoken_vo(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            raise ValueError("spoken_voiceover cannot be blank if provided")
        if len(v) > 400:
            raise ValueError("spoken_voiceover longer than 400 chars; split the scene")
        return v


class Lesson(BaseModel):
    """Learning-science scaffolding for a long-form lesson (specs/005-longform-lesson)."""
    misconception: str  # the common wrong belief the lesson opens with and resolves at the end
    key_terms: list[str]  # English tech terms pre-taught at the start
    chapters: list[str]
    next_episode: str = ""

    @field_validator("key_terms")
    @classmethod
    def _terms(cls, v: list[str]) -> list[str]:
        if not 2 <= len(v) <= 6:
            raise ValueError("lesson.key_terms needs 2-6 terms (pre-training: name them early)")
        return v

    @field_validator("chapters")
    @classmethod
    def _chapters(cls, v: list[str]) -> list[str]:
        if len(v) < 2:
            raise ValueError("lesson.chapters needs at least 2 chapters")
        return v

    @field_validator("misconception")
    @classmethod
    def _misc(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("lesson.misconception is empty")
        return v.strip()


# Claims the channel must never make (ASCI Code ch. I, CCPA 2022/2024 guidelines, YouTube spam policy).
# See the claim table in the long-form research report. Patterns are case-insensitive.
UNSAFE_CLAIMS = [
    (r"\bIQ\b", "IQ claim"),
    (r"brain\s*power|brainpower|बुद्धी\s*वाढ|बुद्धिमत्ता\s*वाढ|मेंदू\s*(?:तल्लख|वाढ)", "brain-power claim"),
    (r"guarantee|गॅरंटी|गॅरेंटी|हमखास", "guaranteed-result claim"),
    (r"100\s*%\s*(?:marks|success|result|selection|यश|मार्क)", "100% result claim"),
    (r"\b\d+\s*x\s*smarter|\d+\s*पट\s*हुशार|topper\s*bana|rank\s*(?:1|one)\b", "smarter/topper/rank claim"),
]


class Brief(BaseModel):
    id: str
    channel: str
    language: Literal["mr", "hi", "en"] = "mr"
    kind: Literal["factual", "fiction"] = "factual"
    title: str
    title_variants: list[str] = Field(default_factory=list)
    description: str
    strategy: str = ""
    platform: Literal["both", "youtube", "instagram"] = "both"
    tags: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    rights_confirmed: bool
    made_for_kids: bool
    synthetic_media_reviewed: bool
    format: Format = Field(default_factory=Format)
    voice: Voice = Field(default_factory=Voice)
    pronunciation: dict[str, str] = Field(default_factory=dict)
    music: Music = Field(default_factory=Music)
    theme: Theme = Field(default_factory=Theme)
    host: Host = Field(default_factory=Host)
    captions: Captions = Field(default_factory=Captions)
    lesson: Lesson | None = None
    scenes: list[Scene]

    @field_validator("id")
    @classmethod
    def _id(cls, v: str) -> str:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", v):
            raise ValueError("id must be kebab-case a-z0-9-")
        return v

    @field_validator("title")
    @classmethod
    def _title(cls, v: str) -> str:
        if not 1 <= len(v) <= 100:
            raise ValueError("title must be 1-100 chars (YouTube limit)")
        return v

    @field_validator("title_variants")
    @classmethod
    def _title_variants(cls, v: list[str]) -> list[str]:
        for item in v:
            if not 1 <= len(item) <= 100:
                raise ValueError("every title_variant must be 1-100 chars (YouTube limit)")
        return v

    @field_validator("description")
    @classmethod
    def _desc(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 5000:
            raise ValueError("description exceeds 5000 bytes")
        return v

    @model_validator(mode="after")
    def _checks(self) -> "Brief":
        if not self.rights_confirmed:
            raise ValueError("rights_confirmed must be true (you own/licensed every asset)")
        if not self.synthetic_media_reviewed:
            raise ValueError("synthetic_media_reviewed must be true (review YouTube AI-disclosure rules)")
        if any(not s.startswith("https://") for s in self.sources):
            raise ValueError("sources must be https URLs")
        if self.kind == "factual" and not self.sources:
            raise ValueError("factual briefs need at least one source URL")
        if not 1 <= len(self.scenes) <= 80:
            raise ValueError("1-80 scenes")
        if sum(len(t) for t in self.tags) + 2 * len(self.tags) > 500:
            raise ValueError("tags exceed 500 chars")
        if self.music.source == "file" and not self.music.file:
            raise ValueError("music.file required when music.source == 'file'")
        if self.voice.provider == "file" and any(not s.vo_file for s in self.scenes):
            raise ValueError("every scene needs vo_file when voice.provider == 'file'")
        if self.language == "mr" and not any(DEVANAGARI.search(s.spoken_voiceover or s.voiceover) for s in self.scenes):
            raise ValueError("language is mr but no voiceover contains Devanagari")
        for i, s in enumerate(self.scenes, 1):
            if s.engine == "blender" and DEVANAGARI.search(json.dumps(s.params, ensure_ascii=False)):
                raise ValueError(
                    f"scene {i}: Blender cannot shape Devanagari; keep Marathi in ost/voiceover "
                    "(rendered by the caption layer) and use Latin/digits in blender params"
                )
        for i, s in enumerate(self.scenes, 1):
            if s.template == "pause_question":
                opts = s.params.get("options") or []
                ans = s.params.get("answer", 0)
                if len(opts) < 2 or not isinstance(ans, int) or not 0 <= ans < len(opts):
                    raise ValueError(f"scene {i}: pause_question needs 2+ options and answer = index of the right one")
        texts = [("title", self.title), ("description", self.description)]
        texts += [("title_variants", t) for t in self.title_variants]
        texts += [(f"scene {i} voiceover", s.voiceover) for i, s in enumerate(self.scenes, 1)]
        for where, text in texts:
            for pat, label in UNSAFE_CLAIMS:
                m = re.search(pat, text, re.IGNORECASE)
                if m:
                    raise ValueError(f"{where}: unsafe {label} '{m.group(0)}' (promise learning/understanding, not IQ, marks or ranks)")
        if self.strategy == "longform_lesson":
            if self.lesson is None:
                raise ValueError("strategy longform_lesson needs a lesson block (misconception, key_terms, chapters)")
            if self.format.height >= self.format.width:
                raise ValueError("longform_lesson must be landscape 16:9 (e.g. 1920x1080)")
            n_pause = sum(1 for s in self.scenes if s.template == "pause_question")
            if n_pause < 2:
                raise ValueError(f"longform_lesson needs at least 2 pause_question scenes (has {n_pause})")
            if not any(s.template == "recap_quiz" for s in self.scenes):
                raise ValueError("longform_lesson needs a recap_quiz scene near the end")
        return self

    def planned_seconds(self) -> float:
        return sum(s.seconds for s in self.scenes)


def check_channel(brief: Brief) -> list[str]:
    """Cross-check against factory/channels.json. Returns warnings."""
    warnings: list[str] = []
    cfg_path = ROOT / "factory" / "channels.json"
    if not cfg_path.exists():
        return ["factory/channels.json not found; channel not checked"]
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    channels = {c["id"]: c for c in cfg.get("channels", [])}
    ch = channels.get(brief.channel)
    if ch is None:
        raise ValueError(f"unknown channel '{brief.channel}' (see factory/channels.json)")
    if ch.get("language") != brief.language:
        raise ValueError(
            f"channel '{brief.channel}' is language '{ch.get('language')}', brief is '{brief.language}'"
        )
    if not ch.get("enabled", False):
        warnings.append(f"channel '{brief.channel}' is disabled in channels.json (drafts only)")
    return warnings


def check_templates(brief: Brief) -> None:
    from .templates import registry

    reg = registry()
    for i, s in enumerate(brief.scenes, 1):
        key = f"{s.engine}:{s.template}"
        if key not in reg:
            known = ", ".join(sorted(k for k in reg if k.startswith(s.engine + ":")))
            raise ValueError(f"scene {i} '{s.name}': unknown template {key}. Known: {known}")


def load(path: str | Path) -> Brief:
    p = Path(path)
    if p.is_dir():
        p = p / "brief.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{p}: invalid JSON: {e}") from e
    import os

    if os.environ.get("MX_VOICE_PROVIDER"):  # e.g. MX_VOICE_PROVIDER=none|edge|google
        prov = os.environ["MX_VOICE_PROVIDER"]
        v = data.setdefault("voice", {})
        v["provider"] = prov
        cur_voice = str(v.get("voice", ""))
        if prov == "edge" and not os.environ.get("MX_VOICE") and not cur_voice.endswith("Neural"):
            v["voice"] = "mr-IN-ManoharNeural"
        elif prov == "google" and not os.environ.get("MX_VOICE") and "-Chirp" not in cur_voice and "-Wavenet" not in cur_voice and "-Neural2" not in cur_voice:
            v["voice"] = "mr-IN-Chirp3-HD-Aoede"
    if os.environ.get("MX_VOICE"):
        data.setdefault("voice", {})["voice"] = os.environ["MX_VOICE"]
    if os.environ.get("MX_VOICE_RATE"):
        data.setdefault("voice", {})["rate"] = os.environ["MX_VOICE_RATE"]
    try:
        brief = Brief.model_validate(data)
    except ValidationError as e:
        raise ValueError(f"{p}: invalid brief\n{e}") from e
    check_templates(brief)
    return brief


def json_schema() -> dict:
    return Brief.model_json_schema()
