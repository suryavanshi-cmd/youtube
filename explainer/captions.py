"""ASS subtitle layer: per-scene on-screen headline (OST) + karaoke Marathi captions.

libass (inside ffmpeg) shapes Devanagari correctly via HarfBuzz, so every
engine — canvas or Blender — gets identical, properly-joined Marathi text.
Layout respects YouTube Shorts UI: nothing important in the bottom ~330px or
the right ~150px.
"""
from __future__ import annotations

import re
from pathlib import Path

from .brief import Brief

PUNCT_END = re.compile(r"[,।.?!;:—–]$")


def ass_color(hex_: str, alpha: int = 0) -> str:
    h = hex_.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def _hex_luma(hex_: str) -> float:
    h = hex_.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ts(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


# Kalam (cartoon OST) draws digits badly: Latin 5 looks like 'ऽ', ५/६ and ९/१ blur together.
# Runs of digits (with ₹ , . % around them) are drawn in Mukta ExtraBold instead; the words stay in Kalam.
DIGIT_RUN = re.compile(r"₹?[0-9०-९][0-9०-९,.]*%?")


def digit_font(text: str, font: str = "Mukta ExtraBold", base: str = "Kalam") -> str:
    """Wrap digit runs of an already-escaped ASS line in a font override."""
    return DIGIT_RUN.sub(lambda m: f"{{\\fn{font}}}{m.group(0)}{{\\fn{base}}}", text)


def chunk_words(words: list[dict], max_chars: int) -> list[list[dict]]:
    chunks, cur, n = [], [], 0
    for w in words:
        L = len(w["text"])
        if cur and (n + 1 + L > max_chars or len(cur) >= 4):
            chunks.append(cur)
            cur, n = [], 0
        cur.append(w)
        n += L + (1 if n else 0)
        if PUNCT_END.search(w["text"]) and n >= max_chars * 0.45:
            chunks.append(cur)
            cur, n = [], 0
    if cur:
        chunks.append(cur)
    return chunks


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: OSTGlow,Mukta ExtraBold,{ost_size},{prim},{prim},{prim},&H00000000,0,0,0,0,100,100,0,0,1,6,0,8,80,80,{ost_v},1
Style: OST,Mukta ExtraBold,{ost_size},{text},{text},&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,3,8,80,80,{ost_v},1
Style: Cap,Mukta Bold,{cap_size},{hl},{text},&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,6,2,2,90,150,{cap_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


CARTOON_STYLES = """Style: OSTGlow,Kalam,{ost_size},&HFF000000,&HFF000000,&HFF000000,&HFF000000,-1,0,0,0,100,100,0,0,1,0,0,8,80,80,{ost_v},1
Style: OST,Kalam,{ost_size},{ink},{ink},{hl},&H00000000,-1,0,0,0,100,100,0,-1.5,3,10,0,8,80,80,{ost_v},1
Style: Cap,Baloo 2 ExtraBold,{cap_size},{acc},{ink},&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,7,0,2,90,150,{cap_v},1
Style: CapHalf,Baloo 2 ExtraBold,{half_size},{acc},{ink},&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,7,0,8,500,120,{half_v},1
"""


ARCHIVE_STYLES = """Style: OSTGlow,Archivo,{ost_size},&HFF000000,&HFF000000,&HFF000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,8,80,80,{ost_v},1
Style: OST,Mukta ExtraBold,{ost_size},{ink},{ink},{paper},&H00000000,0,0,0,0,100,100,-1,0,1,5,0,8,80,80,{ost_v},1
Style: Cap,Mukta Bold,{cap_size},{acc},{ink},{paper},{paper},0,0,0,0,100,100,0,0,3,12,0,2,90,150,{cap_v},1
"""


LIGHT_MINIMAL_STYLES = """Style: OSTGlow,Archivo,{ost_size},&HFF000000,&HFF000000,&HFF000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,8,80,80,{ost_v},1
Style: OST,Archivo,{ost_size},{ink},{ink},{bg},&H00000000,-1,0,0,0,100,100,0,0,1,3,0,8,80,80,{ost_v},1
Style: Cap,Archivo,{cap_size},{ink},{muted},{bg},&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,90,150,{cap_v},1
"""


NOIR_MINIMAL_STYLES = """Style: OSTGlow,Archivo,{ost_size},&HFF000000,&HFF000000,&HFF000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,8,80,80,{ost_v},1
Style: OST,Archivo,{ost_size},{text},{text},{bg},&H00000000,-1,0,0,0,100,100,0,0,1,3,0,8,80,80,{ost_v},1
Style: Cap,Archivo,{cap_size},{text},{muted},{bg},&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,90,150,{cap_v},1
"""


def build(brief: Brief, timing: dict, out: Path) -> Path:
    th, cc = brief.theme, brief.captions
    W, H = brief.format.width, brief.format.height
    wide = W > H
    k = (H / 1080) if wide else (H / 1920)
    ig = (not wide) and getattr(brief, "platform", "both") == "instagram"
    ost_y = int((58 if wide else (305 if ig else 190)) * k)
    cap_y = int((72 if wide else 370) * k)
    ost_sz = int((64 if wide else 84) * k)
    cap_sz = int((56 if wide else 78) * k)
    head = HEADER.format(
        W=W, H=H, ost_size=ost_sz, cap_size=cap_sz, ost_v=ost_y, cap_v=cap_y,
        prim=ass_color(th.primary, 0x30), text=ass_color(th.text), hl=ass_color("#FFD166"),
    )
    if th.style == "archive":
        # archive: small, clean, no glow; OST ink with a paper edge, captions as a paper 'sticker' box
        # (BorderStyle 3) so they read on paper, void and red canvases alike
        styles = ARCHIVE_STYLES.format(ost_size=int((58 if wide else 70) * k), cap_size=int((52 if wide else 66) * k),
                                       ost_v=ost_y, cap_v=cap_y, ink=ass_color(th.ink), paper=ass_color(th.bg),
                                       acc=ass_color(th.accent))
        head = re.sub(r"Style: OSTGlow.*\nStyle: OST,.*\nStyle: Cap,.*\n", styles, head)
        if wide:
            head = head.replace(f"2,90,150,{cap_y},1", f"2,120,120,{cap_y},1")
    elif th.style == "cartoon":
        c_ost_sz = int((62 if wide else 80) * k)
        c_cap_sz = int((54 if wide else 76) * k)
        c_half_sz = int((52 if wide else 66) * k)
        c_half_v = int((72 if wide else 1215) * k)
        styles = CARTOON_STYLES.format(ost_size=c_ost_sz, cap_size=c_cap_sz, ost_v=ost_y if wide else int((305 if ig else 180) * k), cap_v=cap_y,
                                       ink=ass_color(th.ink), hl=ass_color("#FFE066"), acc=ass_color(th.accent),
                                       half_size=c_half_sz, half_v=c_half_v)
        head = re.sub(r"Style: OSTGlow.*\nStyle: OST,.*\nStyle: Cap,.*\n", styles, head)
        if wide:
            head = head.replace(f"2,90,150,{cap_y},1", f"2,120,120,{cap_y},1")
            ml, mr = ("120", "460") if brief.host.side == "right" else ("460", "120")
            head = head.replace(f"8,500,120,{c_half_v},1", f"2,{ml},{mr},{c_half_v},1")
    elif th.style == "neon" and _hex_luma(th.bg) >= 180:
        # Pure minimalist light/white canvas: crisp jet-black spoken words, slate-gray upcoming words, zero dark border.
        styles = LIGHT_MINIMAL_STYLES.format(
            ost_size=int((60 if wide else 74) * k), cap_size=int((52 if wide else 68) * k),
            ost_v=ost_y, cap_v=cap_y, ink=ass_color(th.ink), muted=ass_color(th.muted), bg=ass_color(th.bg),
        )
        head = re.sub(r"Style: OSTGlow.*\nStyle: OST,.*\nStyle: Cap,.*\n", styles, head)
        if wide:
            head = head.replace(f"2,90,150,{cap_y},1", f"2,120,120,{cap_y},1")
    elif th.style == "neon" and th.primary.upper() == "#FFFFFF" and th.accent.upper() == "#FFFFFF":
        # Pure monochrome black-and-white noir canvas: crisp pure white spoken words, slate-gray upcoming words.
        styles = NOIR_MINIMAL_STYLES.format(
            ost_size=int((60 if wide else 74) * k), cap_size=int((52 if wide else 68) * k),
            ost_v=ost_y, cap_v=cap_y, text=ass_color(th.text), muted=ass_color(th.muted), bg=ass_color(th.bg),
        )
        head = re.sub(r"Style: OSTGlow.*\nStyle: OST,.*\nStyle: Cap,.*\n", styles, head)
        if wide:
            head = head.replace(f"2,90,150,{cap_y},1", f"2,120,120,{cap_y},1")
    elif wide:
        head = head.replace(f"2,90,150,{cap_y},1", f"2,120,120,{cap_y},1")
    lines = [head]
    for sc, s in zip(timing["scenes"], brief.scenes):
        a, dur = sc["start"], sc["seconds"]
        b = a + dur - 0.04
        if cc.ost and s.ost.strip():
            pop = r"{\fad(120,100)\fscx70\fscy70\t(0,240,\fscx100\fscy100)}"
            ost = digit_font(esc(s.ost)) if th.style == "cartoon" else esc(s.ost)
            lines.append(f"Dialogue: 0,{ts(a + 0.08)},{ts(b)},OSTGlow,,0,0,0,,{{\\blur14}}{pop}{ost}")
            lines.append(f"Dialogue: 1,{ts(a + 0.08)},{ts(b)},OST,,0,0,0,,{pop}{ost}")
        if not cc.enabled or not sc.get("words"):
            continue
        hp = (s.params.get("host") or {}) if isinstance(s.params, dict) else {}
        mode = hp.get("mode", brief.host.mode) if brief.host.enabled else "off"
        half = th.style == "cartoon" and mode == "half"
        chunks = chunk_words(sc["words"], min(cc.max_chars, 15) if (half and not wide) else cc.max_chars)
        for ci, ch in enumerate(chunks):
            st = a + ch[0]["start"]
            en = a + (chunks[ci + 1][0]["start"] if ci + 1 < len(chunks) else ch[-1]["end"] + 0.35)
            en = min(en, b)
            if en - st < 0.12:
                continue
            body = []
            for wi, w in enumerate(ch):
                nxt = ch[wi + 1]["start"] if wi + 1 < len(ch) else w["end"]
                cs = max(1, round((nxt - w["start"]) * 100))
                body.append((f"{{\\kf{cs}}}" if cc.karaoke else "") + esc(w["text"]))
            pop = r"{\fad(60,60)\fscx88\fscy88\t(0,110,\fscx104\fscy104)\t(110,200,\fscx100\fscy100)}"
            lines.append(f"Dialogue: 2,{ts(st)},{ts(en)},{'CapHalf' if half else 'Cap'},,0,0,0,,{pop}" + " ".join(body))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
