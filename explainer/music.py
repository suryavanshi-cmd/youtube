"""Procedural, royalty-free soundtrack generated in numpy.

Beat grid follows the brief BPM; a riser + impact lands on every scene cut so
the music "edits" with the video. Moods: pulse (tech/energetic), calm
(history/culture), epic (big reveals). Output: 48 kHz stereo WAV.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 48000
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def progression(key: str) -> list[list[int]]:
    root, mode = key.split()
    r = 57 + NOTE[root[0]]  # around A3
    if r > 62:
        r -= 12
    if mode == "minor":  # i - VI - III - VII
        degs = [(0, "m"), (8, "M"), (3, "M"), (10, "M")]
    else:  # I - V - vi - IV
        degs = [(0, "M"), (7, "M"), (9, "m"), (5, "M")]
    out = []
    for d, q in degs:
        b = r + d
        if b > r + 7:
            b -= 12
        out.append([b, b + (3 if q == "m" else 4), b + 7])
    return out


class Mix:
    def __init__(self, seconds: float, seed: int = 7):
        self.n = int(seconds * SR) + SR
        self.L = np.zeros(self.n, np.float32)
        self.R = np.zeros(self.n, np.float32)
        self.rng = np.random.default_rng(seed)

    def add(self, t: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0):
        i = int(t * SR)
        if i >= self.n or i < 0:
            return
        sig = sig[: self.n - i] * gain
        self.L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
        self.R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def env(n: int, a: float, d: float, curve: float = 5.0) -> np.ndarray:
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-curve * np.clip(t - a, 0, None) / max(d, 1e-4))
    return (att * dec).astype(np.float32)


def tone(f: float, dur: float, harmonics: int = 6, kind: str = "saw", detune: float = 0.0) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        if kind == "square" and k % 2 == 0:
            continue
        amp = 1 / k
        out += amp * np.sin(2 * np.pi * f * (1 + detune) * k * t)
    return (out / 1.6).astype(np.float32)


def kick(dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    f = 42 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 7)).astype(np.float32)


def noise_hit(rng, dur, hp=True, decay=40.0):
    x = rng.uniform(-1, 1, int(dur * SR)).astype(np.float32)
    if hp:
        x = np.diff(x, prepend=0)  # crude high-pass
    return x * np.exp(-np.arange(len(x)) / SR * decay).astype(np.float32)


def clap(rng, dur=0.25):
    x = rng.uniform(-1, 1, int(dur * SR)).astype(np.float32)
    k = np.ones(12, np.float32) / 12
    x = x - np.convolve(x, k, mode="same")  # band-ish
    e = np.exp(-np.arange(len(x)) / SR * 22)
    for o in (0.0, 0.012, 0.024):  # 3 flams
        e[int(o * SR):] += 0.6 * np.exp(-np.arange(len(x) - int(o * SR)) / SR * 60)
    return (x * e * 0.5).astype(np.float32)


def pluck(f, dur=0.35):
    """Marimba-ish pluck for the playful mood."""
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
    return (x * np.exp(-t * 9)).astype(np.float32)


def pop(dur=0.12):
    t = np.arange(int(dur * SR)) / SR
    f = 500 + 900 * (t / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)).astype(np.float32)


def tick(dur=0.045, f0=1800.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 95)).astype(np.float32)


def whoosh(rng, dur=0.28):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / max(dur, 1e-4)
    x = rng.uniform(-1, 1, n).astype(np.float32)
    x = np.diff(x, prepend=0)
    sweep = np.sin(2 * np.pi * np.cumsum(220 + 1800 * np.sin(np.pi * u)) / SR) * 0.25
    win = np.sin(np.pi * u) ** 1.6
    return ((x * 0.65 + sweep) * win).astype(np.float32)


def ding(f=1046.5, dur=0.38):
    t = np.arange(int(dur * SR)) / SR
    sig = 0.65 * np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * (f * 1.5) * t)
    return (sig * np.exp(-t * 10)).astype(np.float32)


def buzz(dur=0.24):
    t = np.arange(int(dur * SR)) / SR
    sig = tone(110.0, dur, harmonics=5, kind="saw")
    return (sig * np.exp(-t * 10)).astype(np.float32)


def riser(rng, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n).astype(np.float32)
    x = np.diff(x, prepend=0)
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 2400 * (t / dur) ** 2) / SR) * 0.3
    return ((x * 0.5 + sweep) * (t / dur) ** 2).astype(np.float32)


def impact(rng):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 1.5) + 28) / SR) * np.exp(-t * 2.5)
    nz = rng.uniform(-1, 1, n) * np.exp(-t * 9) * 0.4
    nz = np.convolve(nz, np.ones(30) / 30, mode="same")  # low-pass-ish
    return (sub * 0.9 + nz).astype(np.float32)


# ---------------------------------------------------------------- archive-style tactile foley + lofi bed
def rhodes(f, dur=1.6):
    """Electric-piano-ish tone: sine + soft bell partial + slow tremolo."""
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * f * 7.02 * t) * np.exp(-t * 22)
    trem = 1 - 0.18 * (0.5 + 0.5 * np.sin(2 * np.pi * 4.2 * t))
    return (x * trem * np.exp(-t * 1.6) * np.minimum(1, t / 0.008)).astype(np.float32)


def upright(f, dur=0.45):
    """Plucked upright bass."""
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 12)
    return (x * np.exp(-t * 5.5) * np.minimum(1, t / 0.004)).astype(np.float32)


def scribble(rng, dur=0.38):
    """Pencil / dry-marker scratch: band-limited noise with stroke-rate amplitude wobble."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n).astype(np.float32)
    x = x - np.convolve(x, np.ones(6, np.float32) / 6, mode="same")
    strokes = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 7.5 * t + rng.uniform(0, 3)))
    win = np.sin(np.pi * t / dur) ** 0.6
    return (x * strokes * win * 0.55).astype(np.float32)


def paper(rng, dur=0.32):
    """Paper rustle / tear: crackly noise bursts."""
    n = int(dur * SR)
    x = rng.uniform(-1, 1, n).astype(np.float32)
    gate = (rng.uniform(0, 1, n // 240 + 1) > 0.45).astype(np.float32).repeat(240)[:n]
    sm = np.convolve(gate, np.ones(80, np.float32) / 80, mode="same")
    x = np.diff(x, prepend=0) * sm
    return (x * np.exp(-np.arange(n) / SR * 7) * 0.7).astype(np.float32)


def shutter(rng):
    """Mechanical camera shutter: two short clicks."""
    a = noise_hit(rng, 0.03, decay=160) * 0.9
    b = noise_hit(rng, 0.05, decay=110) * 0.7
    out = np.zeros(int(0.12 * SR), np.float32)
    out[: len(a)] += a
    o = int(0.055 * SR)
    out[o:o + len(b)] += b[: len(out) - o]
    return out


def thud(dur=0.6):
    """Soft sub drop for a hard cut."""
    t = np.arange(int(dur * SR)) / SR
    f = 38 + 60 * np.exp(-t * 18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)).astype(np.float32)


def vinyl(rng, seconds):
    """Vinyl crackle + hiss bed."""
    n = int(seconds * SR)
    x = rng.normal(0, 0.012, n).astype(np.float32)
    clicks = rng.uniform(0, 1, n) > 0.99985
    x[clicks] += rng.uniform(-0.6, 0.6, int(clicks.sum())).astype(np.float32)
    return np.convolve(x, np.array([0.6, 0.3, 0.1], np.float32), mode="same")


def render_lofi(m: "Mix", total, boundaries, bpm, chords):
    """Swung boom-bap bed: rhodes 7ths, walking upright, swung hats, vinyl; drops out before each cut."""
    rng = m.rng
    beat = 60.0 / bpm
    bar = beat * 4
    end = total - 1.0
    gaps = [(bt - 0.32, bt) for bt in boundaries if 0.5 < bt < total - 0.2]  # breath before the cut
    in_gap = lambda tt: any(a <= tt < b for a, b in gaps)
    m.add(0.0, vinyl(rng, total + 0.5), 1.0)
    nb = int(np.ceil(total / bar))
    for b in range(nb):
        t0 = b * bar
        ch = chords[b % 4]
        for i, nm in enumerate((ch[0], ch[1], ch[2], ch[0] + 10)):  # add the 7th
            m.add(t0 + i * 0.012, rhodes(midi_hz(nm), min(bar * 1.1, 2.4)), 0.075, -0.3 + 0.2 * i)
        walk = [ch[0] - 24, ch[1] - 24, ch[2] - 24, ch[0] - 23]
        for q in range(4):
            tt = t0 + q * beat
            if tt < end and not in_gap(tt):
                m.add(tt, upright(midi_hz(walk[q]), beat * 0.95), 0.34)
    sw = 0.62  # swing ratio
    for bi in range(int(end / beat)):
        t = bi * beat
        if t < min(boundaries[0] if boundaries else 2.0, 2.0) - 1e-3:
            continue
        if not in_gap(t):
            if bi % 4 == 0 or (bi % 4 == 2 and bi % 8 == 6):
                m.add(t, kick(0.35), 0.55)
            if bi % 4 == 1 and bi % 8 == 1:
                m.add(t + beat * sw, kick(0.3), 0.35)
            if bi % 2 == 1:
                m.add(t, clap(rng, 0.18), 0.22, 0.1)
        for off in (0.0, beat * sw):
            if not in_gap(t + off):
                m.add(t + off, noise_hit(rng, 0.04, decay=90), 0.05 if off else 0.07, 0.3)
    for bt in boundaries:
        if 0.5 < bt < total - 0.2:
            m.add(bt, thud(), 0.55)
            m.add(max(0.0, bt - 0.02), paper(rng, 0.22), 0.18)
    m.add(max(0, total - 2.0), riser(rng, 1.8), 0.08)


def render(total: float, boundaries: list[float], out: Path, bpm: int = 120,
           key: str = "A minor", mood: str = "pulse", seed: int = 7,
           sfx: list[tuple[float, str]] | None = None) -> Path:
    m = Mix(total + 1.0, seed)
    rng = m.rng
    beat = 60.0 / bpm
    bar = beat * 4
    chords = progression(key)
    end = total - 1.2  # drums drop out for the tail
    intro = min(boundaries[0] if boundaries else 3.0, 4.0)
    if mood == "lofi":
        render_lofi(m, total, boundaries, bpm, chords)

    # pads (all moods)
    nb = 0 if mood == "lofi" else int(np.ceil(total / (bar * 2)))
    for b in range(nb):
        t0 = b * bar * 2
        ch = chords[b % 4]
        dur = min(bar * 2, total + 0.8 - t0)
        if dur <= 0.1:
            break
        for nmid in ch:
            for det, pan in ((-0.004, -0.5), (0.004, 0.5)):
                sig = tone(midi_hz(nmid), dur, 5, "saw", det)
                e = np.minimum(1, np.minimum(np.arange(len(sig)) / (0.4 * SR), (len(sig) - np.arange(len(sig))) / (0.3 * SR)))
                m.add(t0, sig * e.astype(np.float32), {"calm": 0.05, "playful": 0.018}.get(mood, 0.035), pan)
        # bass
        if mood == "playful":
            for q in range(int(dur / beat)):
                tt = t0 + q * beat
                if tt < end:
                    m.add(tt, pluck(midi_hz(ch[0 if q % 2 == 0 else 2] - 12), 0.5), 0.32)
        elif mood == "calm":
            sig = tone(midi_hz(ch[0] - 12), dur, 3, "saw") * env(int(dur * SR), 0.05, dur, 2)
            m.add(t0, sig, 0.18)
        elif t0 >= intro - 1e-3 and t0 < end:
            for e8 in range(int(dur / (beat / 2))):
                tt = t0 + e8 * beat / 2
                if tt >= end:
                    break
                m.add(tt, tone(midi_hz(ch[0] - 12), beat / 2 * 0.9, 4, "saw") * env(int(beat / 2 * 0.9 * SR), 0.005, 0.25, 3), 0.17)
        # arp
        step = beat / 4 if mood == "pulse" else beat / 2
        if mood == "playful":
            pat = [0, 2, 1, 2, 0, 1, 2, 1]
            for kk in range(int(dur / step)):
                tt = t0 + kk * step
                if tt >= end + 0.8:
                    break
                if kk % 8 in (3, 7) and (b + kk) % 3 == 0:
                    continue  # breathing gaps
                m.add(tt, pluck(midi_hz(ch[pat[kk % 8]] + 12 + (12 if kk % 8 == 4 else 0)), 0.3), 0.11, 0.3 if kk % 2 else -0.3)
        elif t0 >= (intro if mood == "pulse" else 0) - 1e-3:
            for k in range(int(dur / step)):
                tt = t0 + k * step
                if tt >= end + 0.8:
                    break
                note = ch[k % 3] + (12 if (k // 3) % 2 else 24)
                g = 0.05 if mood == "pulse" else 0.04
                m.add(tt, tone(midi_hz(note), 0.16, 5, "square") * env(int(0.16 * SR), 0.002, 0.1, 5), g, 0.35 if k % 2 else -0.35)

    # drums
    nbeats = 0 if mood == "lofi" else int(end / beat)
    for b in range(nbeats):
        t = b * beat
        if mood == "playful":
            if t < intro:
                continue
            if b % 4 in (0, 2):
                m.add(t, kick(0.25), 0.35)
            if b % 2 == 1:
                m.add(t, noise_hit(rng, 0.05, decay=80), 0.12, 0.25)  # finger snap
            m.add(t + beat / 2, noise_hit(rng, 0.03), 0.035, -0.3)
            continue
        if mood == "calm":
            if t >= intro and b % 2 == 1:
                m.add(t, noise_hit(rng, 0.06), 0.05, 0.2)
            continue
        if t < intro:
            if mood == "pulse" and b % 4 == 0 and b > 0:
                m.add(t, kick(), 0.7)
            continue
        if mood == "epic":
            if b % 2 == 0:
                m.add(t, kick(0.7), 1.0)
            if b % 4 == 3:
                m.add(t, clap(rng), 0.5)
            continue
        m.add(t, kick(), 0.85)
        if b % 2 == 1:
            m.add(t, clap(rng), 0.45)
        m.add(t + beat / 2, noise_hit(rng, 0.07), 0.09, 0.3)
        if total > 20 and t > total * 0.4:
            m.add(t + beat / 4, noise_hit(rng, 0.05), 0.04, -0.3)
            m.add(t + 3 * beat / 4, noise_hit(rng, 0.05), 0.04, -0.3)

    # transitions: riser into every cut, impact on it
    for bt in ([] if mood == "lofi" else boundaries):
        if bt <= 0.5 or bt >= total - 0.2:
            continue
        if mood == "playful":
            m.add(bt - 0.25, riser(rng, 0.25), 0.05)
            m.add(bt, pop(), 0.35)
            continue
        m.add(bt - 0.7, riser(rng, 0.7), 0.16 if mood != "calm" else 0.08)
        m.add(bt, impact(rng), 0.5 if mood != "calm" else 0.25)
    if mood not in ("playful", "lofi"):
        m.add(0.0, impact(rng), 0.6)
    if mood != "lofi":
        m.add(max(0, total - 2.4), riser(rng, 2.2), 0.22)

    # intra-scene cue-synced micro-SFX (Fireship/Reels tactile pacing)
    for st, kind in (sfx or ()):
        if st < 0 or st > total:
            continue
        if kind == "pop":
            m.add(st, pop(), 0.42)
        elif kind in ("tick", "key"):
            m.add(st, tick(f0=1650.0 if kind == "key" else 1950.0), 0.32)
        elif kind == "whoosh":
            m.add(max(0.0, st - 0.12), whoosh(rng), 0.35)
        elif kind == "ding":
            m.add(st, ding(), 0.38)
        elif kind == "buzz":
            m.add(st, buzz(), 0.38)
        elif kind == "scribble":
            m.add(st, scribble(rng), 0.5)
        elif kind == "paper":
            m.add(st, paper(rng), 0.45)
        elif kind == "shutter":
            m.add(st, shutter(rng), 0.6)
        elif kind == "thud":
            m.add(st, thud(), 0.6)

    # master: soft clip + normalize + fade out
    x = np.stack([m.L, m.R], axis=1)[: int((total + 0.05) * SR)]
    x = np.tanh(x * 1.4) / np.tanh(1.4)
    peak = np.max(np.abs(x)) or 1
    x = x / peak * 0.89
    fo = int(0.6 * SR)
    x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    pcm = (x * 32767).astype("<i2")
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out
