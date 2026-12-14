"""Shared helpers for manim-engine templates. Runs inside the Manim interpreter (see engines/manim_engine.py),
so it must not import the explainer package (pydantic, playwright...) — only manim + stdlib.

A template module defines `class Template(MX)` with a `build()` method. The base class:
  * sets the series look (theme colours, cartoon ink outlines, Mukta / IBM Plex Mono fonts),
  * draws the same top progress bar + "N / M" counter as the html runtime,
  * gives time helpers that keep the clip exactly `dur` seconds and in sync with the voiceover:
      self.until(t)            hold until scene time t (seconds)
      self.at(spec, default)   resolve a time spec: 0.4 (fraction of dur) | "3.2s" | {"cue": id} | {"word": "KV"}
      self.anim(t, *anims, rt) start animations at time t, never running past the end of the scene
Layout: 1 manim unit = 120 px on a 1080-wide frame. `self.box` is the free content area between the
headline (top, libass) and the captions (bottom, libass): a dict with x0, x1, y0, y1, cx, cy, w, h.
Rendering is a pure function of the job: no clock, no unseeded randomness.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import manimpango
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, Create, FadeIn, Line, Rectangle, RoundedRectangle, Scene,
                   Text, ValueTracker, VGroup, always_redraw, config, rate_functions)

PX = 120.0  # pixels per manim unit (frame width 9 units on a 1080 px portrait frame)
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
UI_FONT = "Mukta"
MONO_FONT = "IBM Plex Mono"
_FONTS_DONE = False


def register_fonts() -> None:
    global _FONTS_DONE
    if _FONTS_DONE:
        return
    root = Path(os.environ.get("MX_FONTS") or Path(__file__).resolve().parents[2] / "assets" / "fonts")
    for ttf in sorted(root.glob("*.ttf")):
        manimpango.register_font(str(ttf))
    _FONTS_DONE = True


DEFAULT_THEME = {"style": "cartoon", "bg": "#FFFFFF", "ink": "#1D1D24", "primary": "#2F6BFF", "accent": "#FF7A1A",
                 "good": "#1FAA59", "text": "#1D1D24", "muted": "#6B6F80", "bad": "#E5484D"}


def mix(a: str, b: str, k: float) -> str:
    """Blend hex colour a toward b by k (0..1)."""
    pa = [int(a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    pb = [int(b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(pa, pb))


class MX(Scene):
    """Base class for every manim template."""

    def __init__(self, job: dict, **kw):
        register_fonts()
        self.job = job
        self.p = job["scene"].get("params") or {}
        th = {**DEFAULT_THEME, **(job.get("theme") or {})}
        th.setdefault("ink", th.get("text", "#1D1D24"))
        self.T = th
        self.dark = th.get("style") != "cartoon" and th.get("style") != "archive"
        self.dur = float(job["seconds"])
        self.fps = int(job["fps"])
        self.words = job.get("words") or []
        self.cues = {c["id"]: c for c in (job.get("cues") or [])}
        fw, fh = config.frame_width, config.frame_height
        self.FW, self.FH = fw, fh
        self.wide = fw > fh
        # free area between libass headline (top) and captions (bottom)
        if self.wide:
            y1, y0, x0, x1 = fh / 2 - 1.55, -fh / 2 + 1.9, -fw / 2 + 0.9, fw / 2 - 0.9
        else:
            y1, y0, x0, x1 = fh / 2 - 330 / PX, -fh / 2 + 520 / PX, -3.85, 3.85
        self.box = {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2,
                    "w": x1 - x0, "h": y1 - y0}
        super().__init__(**kw)

    # ------------------------------------------------------------------ time
    def now(self) -> float:
        return float(self.renderer.time)

    def until(self, t: float) -> None:
        d = min(t, self.dur) - self.now()
        if d > 0.5 / self.fps:
            self.wait(d)

    def at(self, spec, default: float = 0.0) -> float:
        """Scene time for a spec: fraction (0..1) of dur, "2.5s", {"cue": id}, {"word": text, "n": 1}."""
        if spec is None:
            return default
        if isinstance(spec, (int, float)):
            return float(spec) * self.dur if 0 <= spec <= 1 else float(spec)
        if isinstance(spec, str) and spec.endswith("s"):
            return float(spec[:-1])
        if isinstance(spec, dict):
            if "cue" in spec and spec["cue"] in self.cues:
                return float(self.cues[spec["cue"]]["t"])
            if "word" in spec:
                n, want = int(spec.get("n", 1)), str(spec["word"]).lower()
                for w in self.words:
                    if want in w["text"].lower():
                        n -= 1
                        if n == 0:
                            return float(w["start"])
            if "at" in spec:
                return self.at(spec["at"], default)
        return default

    def anim(self, t: float, *anims, rt: float = 0.6, rate=rate_functions.smooth) -> None:
        self.until(t)
        left = self.dur - self.now() - 0.5 / self.fps
        if left <= 1.0 / self.fps:
            for a in anims:  # no time left: jump to the end state
                self.add(a.mobject) if hasattr(a, "mobject") else None
            return
        self.play(*anims, run_time=max(1.0 / self.fps, min(rt, left)), rate_func=rate)

    # ------------------------------------------------------------------ look
    def txt(self, s: str, size: float = 40, color: str | None = None, weight: str = "BOLD", mono: bool = False):
        """Text at roughly `size` px cap height. Devanagari is shaped by Pango (unlike Blender)."""
        font = MONO_FONT if mono and not DEVANAGARI.search(s) else UI_FONT
        t = Text(str(s), font=font, weight=weight, color=color or self.T["text"], font_size=size * 0.75)
        return t

    def card(self, w: float, h: float, fill: str | None = None, stroke: str | None = None, r: float = 0.22,
             sw: float = 5, shadow: bool = True):
        """Cartoon card: ink outline + offset shadow, like the html runtime's g.card in cartoon style."""
        ink = stroke or self.T["ink"]
        body = RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=ink, stroke_width=sw,
                                fill_color=fill or "#FFFFFF", fill_opacity=1)
        if not shadow:
            return body
        sh = RoundedRectangle(width=w, height=h, corner_radius=r, stroke_width=0, fill_color=ink, fill_opacity=0.13)
        sh.shift(RIGHT * 7 / PX + DOWN * 9 / PX)
        return VGroup(sh, body)

    def chip(self, label: str, fill: str, w: float | None = None, h: float = 0.62, size: float = 30,
             color: str | None = None):
        t = self.txt(label, size, color)
        c = self.card(w or max(h, t.width + 0.45), h, fill=fill, r=0.14, sw=4, shadow=False)
        t.move_to(c)
        return VGroup(c, t)

    def chrome(self) -> None:
        """Top progress bar + scene counter, matching the html runtime."""
        i, n = int(self.job.get("index", 0)), max(1, int(self.job.get("total", 1)))
        y = self.FH / 2 - 5 / PX
        base = Line(LEFT * self.FW / 2 + UP * y, RIGHT * self.FW / 2 + UP * y, stroke_width=10 * PX / 120,
                    color="#ECECEC")
        k = ValueTracker(i / n)
        bar = always_redraw(lambda: Line(LEFT * self.FW / 2 + UP * y,
                                         LEFT * self.FW / 2 + RIGHT * max(0.001, self.FW * k.get_value()) + UP * y,
                                         stroke_width=10, color=self.T["primary"]))
        lab = self.txt(f"{i + 1} / {n}", 22, self.T["muted"], weight="SEMIBOLD")
        lab.move_to(LEFT * (self.FW / 2 - 100 / PX) + UP * (self.FH / 2 - 114 / PX))
        self.add(base, bar, lab)
        self._progress = k

    # ------------------------------------------------------------------ run
    def construct(self) -> None:
        self.camera.background_color = self.T["bg"]
        self.chrome()
        i, n = int(self.job.get("index", 0)), max(1, int(self.job.get("total", 1)))
        self._progress.add_updater(lambda m, dt: m.set_value(
            (i + min(1.0, self.now() / max(self.dur, 1e-6))) / n))
        self.build()
        self.until(self.dur)

    def build(self) -> None:  # pragma: no cover - templates override
        raise NotImplementedError


__all__ = ["MX", "PX", "mix", "register_fonts", "DEVANAGARI", "ORIGIN", "UP", "DOWN", "LEFT", "RIGHT", "FadeIn",
           "Create", "Rectangle"]
