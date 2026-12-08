"""Marathi explainer video factory — CLI.

  python -m explainer setup                         fonts + dependency check
  python -m explainer templates [--engine html]     catalogue for scene planning
  python -m explainer new <id> --channel marathi_sense --title "..."
  python -m explainer validate explainers/<id>
  python -m explainer voice    explainers/<id>      TTS + timing.json
  python -m explainer voice-samples explainers/<id> --provider sarvam --voices shubh,manan,shreya,ishita
  python -m explainer still    explainers/<id> --scene 3 --t 1.5
  python -m explainer preview  explainers/<id>      live scrub player in your browser
  python -m explainer render   explainers/<id> [--scenes 2,5] [--draft]
  python -m explainer assemble explainers/<id>      music + captions + mix -> videos/<id>.mp4
  python -m explainer build    explainers/<id> [--draft]   all of the above
  python -m explainer qa       explainers/<id>      checks + contact sheet
  python -m explainer upload-cmd explainers/<id>    prints the (private) upload.py command
Nothing here uploads or publishes.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from . import brief as B
from . import captions, music, qa, tts
from .paths import FONTS, ROOT, build_dir, out_video

FONT_URLS = {
    "Mukta-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/Mukta-SemiBold.ttf",
    "Mukta-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/Mukta-Bold.ttf",
    "Mukta-ExtraBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/Mukta-ExtraBold.ttf",
    "IBMPlexMono-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-SemiBold.ttf",
    "Archivo.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/archivo/Archivo%5Bwdth,wght%5D.ttf",
    "OFL-Mukta.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/mukta/OFL.txt",
    # cartoon style: Baloo 2 (rounded, body + captions) and Kalam (hand-written headlines)
    "Baloo2-VF.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/baloo2/Baloo2%5Bwght%5D.ttf",
    "Kalam-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/Kalam-Bold.ttf",
    "OFL-Baloo2.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/baloo2/OFL.txt",
    "OFL-Kalam.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/OFL.txt",
}


def static_baloo():
    """libass needs static weights; cut ExtraBold/Bold instances from the variable font."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    for wght, style in ((800, "ExtraBold"), (700, "Bold")):
        dst = FONTS / f"Baloo2-{style}.ttf"
        if dst.exists():
            continue
        f = instancer.instantiateVariableFont(TTFont(FONTS / "Baloo2-VF.ttf"), {"wght": wght}, updateFontNames=True)
        name = f["name"]
        for rec in list(name.names):
            if rec.nameID in (1, 4, 6, 16, 17):
                name.removeNames(nameID=rec.nameID)
        fam = f"Baloo 2 {style}"
        name.setName(fam, 1, 3, 1, 0x409)
        name.setName("Regular", 2, 3, 1, 0x409)
        name.setName(fam, 4, 3, 1, 0x409)
        name.setName(f"Baloo2-{style}", 6, 3, 1, 0x409)
        f["OS/2"].usWeightClass = 400
        f["OS/2"].fsSelection = (f["OS/2"].fsSelection | 0x40) & ~0x21
        f["head"].macStyle = 0
        f.save(dst)


def log(*a):
    print(*a, flush=True)


def parse_scenes(spec: str | None, n: int) -> list[int]:
    if not spec:
        return list(range(n))
    out = set()
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a) - 1, int(b)))
        else:
            out.add(int(part) - 1)
    return sorted(i for i in out if 0 <= i < n)


def get_timing(b: B.Brief, need_vo: bool) -> dict:
    tm = tts.load_timing(b)
    if tm is None:
        if need_vo:
            raise RuntimeError("no timing.json — run `voice` first")
        tm = tts.planned_timing(b)
    return tm


# ------------------------------------------------------------------ commands
def cmd_setup(a):
    FONTS.mkdir(parents=True, exist_ok=True)
    for name, url in FONT_URLS.items():
        dst = FONTS / name
        if dst.exists() and dst.stat().st_size > 1000:
            continue
        log(f"  downloading {name}")
        urllib.request.urlretrieve(url, dst)
    static_baloo()
    ok = True
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool)
        log(f"  {tool:8s} {'OK ' + found if found else 'MISSING (brew install ffmpeg)'}")
        ok &= bool(found)
    if shutil.which("ffmpeg"):
        filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        has_ass = " ass " in filters
        log(f"  libass   {'OK' if has_ass else 'MISSING — install an ffmpeg build with libass'}")
        ok &= has_ass
    try:
        import playwright  # noqa: F401
        log("  playwright OK (if Chrome is missing: python -m playwright install chromium)")
    except ImportError:
        log("  playwright MISSING (pip install -r explainer/requirements.txt)")
        ok = False
    try:
        import edge_tts  # noqa: F401
        log("  edge-tts OK")
    except ImportError:
        log("  edge-tts MISSING")
    import os
    for k, what in (("SARVAM_API_KEY", "Sarvam Bulbul (best Marathi)"), ("GOOGLE_TTS_API_KEY", "Google Chirp 3 HD"), ("ELEVENLABS_API_KEY", "ElevenLabs")):
        log(f"  {k:20s} {'set' if os.environ.get(k) else 'not set'}  ({what})")
    try:
        from .engines.blender_engine import find_blender
        log(f"  blender  OK {find_blender()[0]}")
    except RuntimeError as e:
        log(f"  blender  optional — {e}")
    log("ready" if ok else "fix the MISSING items above")


def cmd_templates(a):
    from .templates import describe
    print(describe(a.engine))


def cmd_schema(a):
    print(json.dumps(B.json_schema(), indent=2, ensure_ascii=False))


def cmd_new(a):
    d = ROOT / "explainers" / a.id
    if (d / "brief.json").exists():
        raise SystemExit(f"{d}/brief.json exists")
    (d / "assets").mkdir(parents=True, exist_ok=True)
    skel = {
        "id": a.id, "channel": a.channel, "language": "mr", "kind": "factual",
        "title": a.title or "शीर्षक #Shorts", "description": "", "tags": ["मराठी", "Marathi"],
        "sources": [], "rights_confirmed": False, "made_for_kids": False, "synthetic_media_reviewed": False,
        "voice": {"provider": "edge", "voice": "mr-IN-AarohiNeural", "rate": "+6%"},
        "music": {"source": "procedural", "bpm": 120, "key": "A minor", "mood": "pulse", "volume": 0.3},
        "scenes": [
            {"name": "Hook", "engine": "html", "template": "hook_burst", "seconds": 3.5, "ost": "", "voiceover": "…", "params": {"big": "?"}},
            {"name": "Outro", "engine": "html", "template": "outro_cta", "seconds": 3, "ost": "", "voiceover": "…", "params": {"channel": ""}},
        ],
    }
    (d / "brief.json").write_text(json.dumps(skel, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"created {d.relative_to(ROOT)}/brief.json — fill it in, then: python -m explainer validate {d.relative_to(ROOT)}")


def cmd_validate(a):
    b = B.load(a.brief)
    for w in B.check_channel(b):
        log("warning:", w)
    log(f"OK  {b.id}: {len(b.scenes)} scenes, planned {b.planned_seconds():.1f}s (max {b.format.max_seconds}s)")
    if b.planned_seconds() > b.format.max_seconds:
        log("warning: planned seconds exceed max_seconds")
    return b


def cmd_voice(a):
    b = B.load(a.brief)
    only = set(parse_scenes(a.scenes, len(b.scenes))) if a.scenes else None
    tm = tts.synthesize(b, only, log)
    for sc in tm["scenes"]:
        flag = f"  (+{sc['grew']:.1f}s to fit VO)" if sc["grew"] > 0.05 else ""
        log(f"  {sc['index'] + 1:02d} {sc['name']:<16} {sc['seconds']:5.2f}s  vo {sc['vo_seconds']:.2f}s{flag}")
    log(f"total {tm['total']:.2f}s (max {b.format.max_seconds}s)")
    if tm["total"] > b.format.max_seconds:
        log("warning: over max_seconds — shorten voiceovers (scriptwriter) or raise format.max_seconds")
    return tm


def cmd_voice_samples(a):
    b = B.load(a.brief)
    outs = tts.samples(b, a.provider, [x.strip() for x in a.voices.split(",") if x.strip()], a.scene - 1, log)
    for o in outs:
        log(o.relative_to(ROOT))


def _render(b: B.Brief, tm: dict, idx: list[int], draft: bool):
    bj = json.loads(b.model_dump_json())
    sd = build_dir(b.id) / "scenes"
    fps = b.format.fps
    html_idx = [i for i in idx if b.scenes[i].engine == "html"]
    bl_idx = [i for i in idx if b.scenes[i].engine == "blender"]
    if html_idx:
        from .engines import html_engine
        html_engine.render_scenes(bj, tm, html_idx, sd, fps, quality=0.8 if draft else 0.93, crf=23 if draft else 17, log=log)
    if bl_idx:
        from .engines import blender_engine
        blender_engine.render_scenes(bj, tm, bl_idx, sd, fps, scale=0.5 if draft else 1.0, samples=8 if draft else None, stride=2 if draft else 1, log=log)


def cmd_render(a):
    b = B.load(a.brief)
    tm = get_timing(b, need_vo=False)
    idx = parse_scenes(a.scenes, len(b.scenes))
    t0 = time.time()
    _render(b, tm, idx, a.draft)
    log(f"rendered {len(idx)} scene(s) in {time.time() - t0:.0f}s -> build/{b.id}/scenes/")


def cmd_still(a):
    b = B.load(a.brief)
    tm = tts.load_timing(b) or tts.planned_timing(b)
    i = a.scene - 1
    out = build_dir(b.id) / "stills" / f"scene_{a.scene:02d}_{a.t:.2f}.png"
    bj = json.loads(b.model_dump_json())
    if b.scenes[i].engine == "html":
        from .engines import html_engine
        html_engine.still(bj, tm, i, a.t, out)
    else:
        from .engines import blender_engine
        blender_engine.still(bj, i, a.t, b.format.fps, tm["scenes"][i]["seconds"], out)
    log(out)


def cmd_preview(a):
    from .engines import html_engine
    p = Path(a.brief)
    p = p / "brief.json" if p.is_dir() else p
    B.load(p)
    html_engine.preview_server(p, a.port)


def _music_and_captions(b: B.Brief, tm: dict):
    bd = build_dir(b.id)
    if b.music.source == "procedural":
        bounds = [sc["start"] for sc in tm["scenes"][1:]]
        music.render(tm["total"], bounds, bd / "music.wav", b.music.bpm, b.music.key, b.music.mood)
        log("  [music] procedural soundtrack")
    captions.build(b, tm, bd / "captions.ass")
    log("  [captions] OST + karaoke captions")


def cmd_assemble(a):
    from .assemble import assemble
    b = B.load(a.brief)
    tm = get_timing(b, need_vo=b.voice.provider != "none")
    _music_and_captions(b, tm)
    out = assemble(b, tm, log)
    log(f"done -> {out.relative_to(ROOT)}  ({tm['total']:.1f}s)")


def cmd_build(a):
    from .assemble import assemble
    t0 = time.time()
    b = cmd_validate(a)
    log("[1/4] voice")
    tm = tts.synthesize(b, None, log)
    log(f"      total {tm['total']:.2f}s")
    log("[2/4] render")
    _render(b, tm, list(range(len(b.scenes))), a.draft)
    log("[3/4] music + captions")
    _music_and_captions(b, tm)
    log("[4/4] assemble")
    out = assemble(b, tm, log)
    rep = qa.run(b, tm, log)
    log(f"\nvideo   {out.relative_to(ROOT)}  {tm['total']:.1f}s  {rep.get('lufs')} LUFS")
    log(f"review  {Path(rep['contact_sheet']).relative_to(ROOT)}")
    for e in rep["errors"]:
        log("ERROR  ", e)
    for w in rep["warnings"]:
        log("warn   ", w)
    log(f"meta    {out.with_suffix('.json').relative_to(ROOT)}   ({time.time() - t0:.0f}s)")


def cmd_qa(a):
    b = B.load(a.brief)
    tm = get_timing(b, need_vo=False)
    rep = qa.run(b, tm, log)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if not rep["ok"]:
        sys.exit(2)


def cmd_upload_cmd(a):
    b = B.load(a.brief)
    meta = out_video(b.id).with_suffix(".json")
    if not meta.exists():
        raise SystemExit("build the video first")
    m = json.loads(meta.read_text(encoding="utf-8"))
    log("# private upload (review in YouTube Studio before publishing):")
    print(m["upload_command"])


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m explainer", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup").set_defaults(f=cmd_setup)
    s = sub.add_parser("templates"); s.add_argument("--engine", choices=["html", "blender"]); s.set_defaults(f=cmd_templates)  # noqa: E702
    sub.add_parser("schema").set_defaults(f=cmd_schema)
    s = sub.add_parser("voice-samples"); s.add_argument("brief"); s.add_argument("--provider", default="sarvam", choices=["sarvam", "google", "edge", "elevenlabs"]); s.add_argument("--voices", default="shubh,manan,shreya,ishita"); s.add_argument("--scene", type=int, default=1); s.set_defaults(f=cmd_voice_samples)  # noqa: E702
    s = sub.add_parser("new"); s.add_argument("id"); s.add_argument("--channel", default="marathi_sense"); s.add_argument("--title"); s.set_defaults(f=cmd_new)  # noqa: E702
    for name, f in (("validate", cmd_validate), ("voice", cmd_voice), ("render", cmd_render), ("assemble", cmd_assemble),
                    ("build", cmd_build), ("qa", cmd_qa), ("upload-cmd", cmd_upload_cmd), ("still", cmd_still), ("preview", cmd_preview)):
        s = sub.add_parser(name)
        s.add_argument("brief")
        s.set_defaults(f=f)
        if name in ("voice", "render"):
            s.add_argument("--scenes", help="e.g. 1,3-5")
        if name in ("render", "build"):
            s.add_argument("--draft", action="store_true", help="faster, lower quality")
        if name == "still":
            s.add_argument("--scene", type=int, required=True)
            s.add_argument("--t", type=float, default=1.5)
        if name == "preview":
            s.add_argument("--port", type=int, default=8765)
    a = p.parse_args(argv)
    try:
        a.f(a)
    except (ValueError, RuntimeError, FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"explainer: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
