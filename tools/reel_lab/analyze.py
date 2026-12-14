"""reel_lab — measure a short video's editing & motion-design technique.

What Python measures (objective, cheap, repeatable):
  cuts and shot lengths · pacing (cuts / 10 s) · per-shot colour palette (k-means) · canvas type
  (paper / void / colour) · stepped-animation rate ("on 1s / 2s / 3s" = boil) · grain level ·
  text/edge density · camera motion (global shift) · audio onsets, loudness, silence-before-cut
  dropouts, and how tightly cuts land on sound hits (cut↔onset sync).
What an LLM adds (optional --llm, costs API credits): naming techniques it *sees* in the keyframes
  (rotoscope, thermal gradient map, pixel art, collage, hand-drawn boil) and a reusable style recipe.

Usage
  python -m tools.reel_lab.analyze VIDEO.mp4 [VIDEO2.mp4 ...] [--out build/reel_lab] [--llm]
  python -m tools.reel_lab.analyze "https://www.instagram.com/reel/XXXX/"   # needs yt-dlp; only for
        content you have the right to download (your own reels, or for private study).
Outputs per video in <out>/<name>/: report.md, report.json, contact_sheet.jpg, timeline.png,
  style_fingerprint.json (drop-in hints for an archive-style brief).
Needs: ffmpeg/ffprobe on PATH, numpy, opencv-python(-headless), pillow.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SR = 16000
W_ANALYSIS = 270  # frames are analysed at this width (fast, enough for cuts/colour/boil)


# ------------------------------------------------------------------ io
def fetch(src: str, out_dir: Path) -> Path:
    if re.match(r"^https?://", src):
        if not shutil.which("yt-dlp"):
            sys.exit("yt-dlp not found: `pip install yt-dlp` (or brew install yt-dlp), or pass a downloaded .mp4")
        out_dir.mkdir(parents=True, exist_ok=True)
        tpl = str(out_dir / "%(id)s.%(ext)s")
        subprocess.run(["yt-dlp", "-q", "-f", "mp4/best", "-o", tpl, src], check=True)
        files = sorted(out_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not files:
            sys.exit("download produced no mp4")
        return files[-1]
    p = Path(src)
    if not p.exists():
        sys.exit(f"not found: {src}")
    return p


def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    num, den = (v.get("avg_frame_rate") or "30/1").split("/")
    return {"width": int(v.get("width", 0)), "height": int(v.get("height", 0)),
            "fps": float(num) / float(den or 1), "duration": float(j["format"].get("duration", 0)), "has_audio": a is not None}


def read_audio(path: Path) -> np.ndarray | None:
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    return x if len(x) > SR // 4 else None


# ------------------------------------------------------------------ video features
def frames(path: Path):
    cap = cv2.VideoCapture(str(path))
    while True:
        ok, f = cap.read()
        if not ok:
            break
        h, w = f.shape[:2]
        yield cv2.resize(f, (W_ANALYSIS, int(h * W_ANALYSIS / w)), interpolation=cv2.INTER_AREA)
    cap.release()


def hsv_hist(f):
    h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()


def palette(img_bgr, k=5):
    px = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB).reshape(-1, 3).astype(np.float32)
    if len(px) > 6000:
        px = px[np.random.default_rng(0).choice(len(px), 6000, replace=False)]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, lab, cen = cv2.kmeans(px, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lab.flatten(), minlength=k) / len(lab)
    order = np.argsort(-share)
    return [{"hex": "#%02X%02X%02X" % tuple(int(v) for v in cen[i]), "share": round(float(share[i]), 3)} for i in order]


def canvas_kind(img_bgr) -> str:
    b = np.concatenate([img_bgr[:8].reshape(-1, 3), img_bgr[-8:].reshape(-1, 3), img_bgr[:, :8].reshape(-1, 3), img_bgr[:, -8:].reshape(-1, 3)])
    hsv = cv2.cvtColor(b.reshape(-1, 1, 3), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    v, s = float(np.median(hsv[:, 2])), float(np.median(hsv[:, 1]))
    if v < 45:
        return "void"
    if s > 90:
        return "colour"
    if v > 170 and s < 50:
        return "paper"
    return "photo/mixed"


def grain_level(gray) -> float:
    hp = gray.astype(np.float32) - cv2.GaussianBlur(gray, (0, 0), 1.2).astype(np.float32)
    flat = cv2.GaussianBlur(cv2.Laplacian(gray, cv2.CV_32F), (0, 0), 3) ** 2 < 40  # ignore edges
    return round(float(hp[flat].std()) if flat.any() else 0.0, 2)


def analyse_video(path: Path, meta: dict) -> dict:
    fps = meta["fps"] or 30.0
    prev = prev_h = prev_e = None
    diffs, hdist, shifts, grains, edges, keep, eov = [], [], [], [], [], [], []
    ker = np.ones((7, 7), np.uint8)
    for i, f in enumerate(frames(path)):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        h = hsv_hist(f)
        e = cv2.Canny(g, 60, 160) > 0
        if prev_e is not None and e.sum() > 40 and prev_e.sum() > 40:  # line-art layout change, tolerant to boil jitter
            a_in_b = (e & (cv2.dilate(prev_e.astype(np.uint8), ker) > 0)).sum() / e.sum()
            b_in_a = (prev_e & (cv2.dilate(e.astype(np.uint8), ker) > 0)).sum() / prev_e.sum()
            eov.append(float(min(a_in_b, b_in_a)))
        else:
            eov.append(1.0)
        prev_e = e
        if prev is None:
            diffs.append(0.0); hdist.append(0.0); shifts.append(0.0)
        else:
            diffs.append(float(np.mean(cv2.absdiff(g, prev))))
            hdist.append(float(cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA)))
            (dx, dy), _ = cv2.phaseCorrelate(prev.astype(np.float32), g.astype(np.float32))
            shifts.append(float(math.hypot(dx, dy)))
        if i % 3 == 0:
            grains.append(grain_level(g)); edges.append(float(np.mean(cv2.Canny(g, 80, 180) > 0)))
        keep.append(f)  # small frames; a 60 s reel at 270 px is ~100 MB worst case
        prev, prev_h = g, h
    n = len(keep)
    d, hd = np.array(diffs), np.array(hdist)
    # cut = colour-histogram jump well above the local median (adaptive), min 6 frames apart
    thr = np.maximum(0.32, np.median(hd) + 6 * (np.median(np.abs(hd - np.median(hd))) + 1e-3))
    cuts = []
    for i in range(1, n):
        big = d[i] > max(22.0, 8 * float(np.median(d))) or (eov[i] < 0.5 and d[i] > max(8.0, 6 * float(np.median(d))))  # same colours, new layout
        if ((hd[i] > thr and d[i] > 6) or big) and (not cuts or i - cuts[-1] >= 6):
            cuts.append(i)
    bounds = [0] + cuts + [n]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a < 2:
            continue
        mid = keep[(a + b) // 2]
        seg = d[a + 1:b]
        moving = seg > 0.6  # frames that actually change
        uniq = int(moving.sum()) + 1
        eff = uniq / ((b - a) / fps)
        step = fps / max(eff, 1e-3)
        shots.append({
            "start": round(a / fps, 2), "end": round(b / fps, 2), "seconds": round((b - a) / fps, 2),
            "canvas": canvas_kind(mid), "palette": palette(mid),
            "changing_frames_per_s": round(eff, 1),
            "animation_step": "static" if uniq <= 2 else ("on 1s" if step < 1.5 else "on 2s" if step < 2.5 else "on 3s+" if step < 4.5 else "held/slow"),
            "camera_motion_px": round(float(np.mean(shifts[a + 1:b])) if b - a > 1 else 0.0, 2),
            "_mid": (a + b) // 2,
        })
    return {"frames": n, "fps": fps, "cuts_s": [round(c / fps, 2) for c in cuts], "shots": shots,
            "diff_curve": d.tolist(), "grain": round(float(np.median(grains)) if grains else 0, 2),
            "edge_density": round(float(np.median(edges)) if edges else 0, 4), "_keep": keep}


# ------------------------------------------------------------------ audio features
def analyse_audio(x: np.ndarray | None, cuts: list[float], total: float) -> dict:
    if x is None:
        return {"present": False}
    hop, win = 256, 1024
    nfr = 1 + (len(x) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(nfr)[:, None]
    spec = np.abs(np.fft.rfft(x[idx] * np.hanning(win), axis=1))
    flux = np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux = (flux - flux.mean()) / (flux.std() + 1e-6)
    t = np.arange(nfr) * hop / SR
    k = int(0.05 * SR / hop)
    loc = np.array([flux[max(0, i - k): i + k + 1].max() for i in range(nfr)])
    onsets = t[(flux == loc) & (flux > 1.6)].round(3).tolist()
    rms = np.sqrt(np.mean(x[idx] ** 2, axis=1))
    db = 20 * np.log10(rms + 1e-6)
    hits = [min((abs(o - c) for o in onsets), default=9) for c in cuts]
    sync = sum(h <= 0.08 for h in hits) / len(cuts) if cuts else None
    dropouts = 0
    for c in cuts:  # quiet ~0.1-0.4 s right before the cut, then loud = "breath before the drop"
        pre = db[(t > c - 0.4) & (t < c - 0.05)]
        post = db[(t >= c) & (t < c + 0.25)]
        if len(pre) and len(post) and post.max() - np.median(pre) > 12:
            dropouts += 1
    return {"present": True, "onsets_per_s": round(len(onsets) / max(total, 1e-3), 2),
            "loudness_dbfs_median": round(float(np.median(db)), 1),
            "cut_onset_sync": None if sync is None else round(sync, 2),
            "cuts_with_dropout_before": dropouts, "_onsets": onsets, "_flux": flux[::4].tolist(), "_flux_dt": hop * 4 / SR}


# ------------------------------------------------------------------ visuals
def font(sz):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def contact_sheet(v: dict, out: Path):
    shots = v["shots"][:30]
    if not shots:
        return
    tw = 220
    th = int(v["_keep"][0].shape[0] * tw / v["_keep"][0].shape[1])
    cols = 5
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 70)), "#111")
    dr = ImageDraw.Draw(sheet)
    for i, s in enumerate(shots):
        f = cv2.cvtColor(v["_keep"][s["_mid"]], cv2.COLOR_BGR2RGB)
        im = Image.fromarray(f).resize((tw, th))
        x, y = (i % cols) * tw, (i // cols) * (th + 70)
        sheet.paste(im, (x, y))
        px = x
        for c in s["palette"]:
            w = int(tw * c["share"])
            dr.rectangle([px, y + th, px + w, y + th + 18], fill=c["hex"])
            px += w
        dr.text((x + 6, y + th + 22), f"{s['start']:.1f}-{s['end']:.1f}s {s['canvas']}", fill="#ddd", font=font(13))
        dr.text((x + 6, y + th + 42), f"{s['animation_step']} · cam {s['camera_motion_px']}", fill="#999", font=font(12))
    sheet.save(out, quality=88)


def timeline(v: dict, a: dict, out: Path, total: float):
    W, H = 1400, 360
    im = Image.new("RGB", (W, H), "#111")
    dr = ImageDraw.Draw(im)
    def curve(vals, dt, y0, h, col):
        vals = np.asarray(vals, float)
        if not len(vals):
            return
        m = np.percentile(vals, 99) or 1
        pts = [(int(i * dt / total * W), int(y0 + h - min(1, max(0, v_ / m)) * h)) for i, v_ in enumerate(vals)]
        dr.line(pts, fill=col, width=1)
    curve(v["diff_curve"], 1 / v["fps"], 20, 140, "#4FC3F7")
    if a.get("present"):
        curve(a["_flux"], a["_flux_dt"], 190, 140, "#FFB74D")
        for o in a["_onsets"]:
            x = int(o / total * W); dr.line([(x, 320), (x, 340)], fill="#FFB74D")
    for c in v["cuts_s"]:
        x = int(c / total * W); dr.line([(x, 0), (x, H)], fill="#E53935", width=2)
    dr.text((8, 4), "frame change (blue) · cuts (red)", fill="#ccc", font=font(14))
    dr.text((8, 174), "audio onset strength (orange) · onsets (ticks)", fill="#ccc", font=font(14))
    im.save(out)


# ------------------------------------------------------------------ report
def summarise(name, meta, v, a) -> tuple[dict, str]:
    shots = v["shots"]
    lens = [s["seconds"] for s in shots] or [meta["duration"]]
    canv = {}
    steps = {}
    for s in shots:
        canv[s["canvas"]] = canv.get(s["canvas"], 0) + s["seconds"]
        steps[s["animation_step"]] = steps.get(s["animation_step"], 0) + s["seconds"]
    allpal = {}
    for s in shots:
        for c in s["palette"][:3]:
            q = "#%02X%02X%02X" % tuple(int(int(c["hex"][i:i + 2], 16) // 32 * 32 + 16) for i in (1, 3, 5))
            allpal[q] = allpal.get(q, 0) + c["share"] * s["seconds"]
    top = sorted(allpal.items(), key=lambda kv: -kv[1])[:6]
    rep = {
        "name": name, "meta": meta,
        "pacing": {"shots": len(shots), "cuts_per_10s": round(10 * len(v["cuts_s"]) / max(meta["duration"], 1e-3), 2),
                   "avg_shot_s": round(float(np.mean(lens)), 2), "median_shot_s": round(float(np.median(lens)), 2),
                   "first_cut_s": v["cuts_s"][0] if v["cuts_s"] else None},
        "look": {"canvas_seconds": {k: round(x, 1) for k, x in canv.items()}, "animation_step_seconds": {k: round(x, 1) for k, x in steps.items()},
                 "global_palette": [h for h, _ in top], "grain": v["grain"], "edge_density": v["edge_density"]},
        "audio": {k: x for k, x in a.items() if not k.startswith("_")},
        "shots": [{k: x for k, x in s.items() if not k.startswith("_")} for s in shots],
        "cuts_s": v["cuts_s"],
    }
    p, l, au = rep["pacing"], rep["look"], rep["audio"]
    dom = max(canv, key=canv.get) if canv else "?"
    stepdom = max(steps, key=steps.get) if steps else "?"
    md = [f"# reel_lab — {name}", "",
          f"{meta['width']}×{meta['height']} · {meta['fps']:.2f} fps · {meta['duration']:.1f} s", "",
          "## Pacing", f"- {p['shots']} shots, {p['cuts_per_10s']} cuts / 10 s, average shot {p['avg_shot_s']} s (median {p['median_shot_s']} s)",
          f"- first cut at {p['first_cut_s']} s" if p["first_cut_s"] is not None else "- no cuts detected (one continuous shot)", "",
          "## Look", f"- canvas time: {l['canvas_seconds']} (mostly **{dom}**)",
          f"- animation stepping: {l['animation_step_seconds']} (mostly **{stepdom}**; on 2s = 12 drawings/s hand-made feel)",
          f"- palette (time-weighted): {' '.join(l['global_palette'])}",
          f"- grain/texture {l['grain']} (relative: compare videos side by side; flat digital art scores low, paper/film textures high) · edge density {l['edge_density']} (high = line art / text heavy)", "",
          "## Sound"]
    if au.get("present"):
        md += [f"- {au['onsets_per_s']} sound hits / s, median loudness {au['loudness_dbfs_median']} dBFS",
               f"- cuts landing on a sound hit (±80 ms): {au['cut_onset_sync']}" if au["cut_onset_sync"] is not None else "- (no cuts to sync)",
               f"- cuts with a silence/dropout right before: {au['cuts_with_dropout_before']}"]
    else:
        md.append("- no audio track")
    md += ["", "## Shots", "| # | time | canvas | step | cam | palette |", "|---|---|---|---|---|---|"]
    for i, s in enumerate(rep["shots"], 1):
        md.append(f"| {i} | {s['start']}–{s['end']} | {s['canvas']} | {s['animation_step']} | {s['camera_motion_px']} | {' '.join(c['hex'] for c in s['palette'][:4])} |")
    md += ["", "Files: contact_sheet.jpg (one frame per shot + palette), timeline.png (motion vs sound, cuts in red)."]
    return rep, "\n".join(md) + "\n"


def fingerprint(rep: dict) -> dict:
    """Hints for an archive-style brief: scene length, canvases, palette, boil, music feel."""
    pal = rep["look"]["global_palette"]
    return {
        "scene_seconds_target": max(2.0, round(rep["pacing"]["median_shot_s"] * 2.5, 1)),
        "cuts_per_10s": rep["pacing"]["cuts_per_10s"],
        "canvases": sorted(rep["look"]["canvas_seconds"], key=lambda k: -rep["look"]["canvas_seconds"][k]),
        "palette_hint": pal[:4],
        "boil": "12 per second (archive default)" if "on 2s" in rep["look"]["animation_step_seconds"] else "check the stepping table",
        "sfx_density_per_s": rep["audio"].get("onsets_per_s"),
        "sync_cuts_to_sfx": bool(rep["audio"].get("cut_onset_sync") and rep["audio"]["cut_onset_sync"] >= 0.5),
    }


# ------------------------------------------------------------------ optional LLM pass
LLM_PROMPT = """You are a motion designer. The image is a contact sheet: one frame per shot of a short vertical video,
with its colour palette strip and timing. The JSON is measured data (cuts, stepping, palette, audio sync).
Explain the techniques used shot by shot (name them: kinetic type, rotoscope, gradient map, pixel art, collage,
hand-drawn boil, masking, match cut, etc.), then give a 10-rule reusable style recipe and how to reproduce each
rule with an HTML canvas renderer (deterministic, time-based). Be concrete, no fluff."""


def llm_pass(sheet: Path, rep: dict, out: Path, model: str):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        print("  --llm skipped: set ANTHROPIC_API_KEY (this call costs API credits)")
        return
    body = {"model": model, "max_tokens": 2500, "messages": [{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(sheet.read_bytes()).decode()}},
        {"type": "text", "text": LLM_PROMPT + "\n\nMeasured data:\n" + json.dumps({k: rep[k] for k in ("pacing", "look", "audio", "shots")}, ensure_ascii=False)[:20000]},
    ]}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        j = json.load(r)
    out.write_text("".join(b.get("text", "") for b in j.get("content", [])), encoding="utf-8")
    print(f"  llm analysis -> {out}")


def run(src: str, out_root: Path, llm: bool, model: str) -> dict:
    path = fetch(src, out_root / "_downloads")
    name = re.sub(r"[^\w.-]+", "_", path.stem)[:60]
    od = out_root / name
    od.mkdir(parents=True, exist_ok=True)
    meta = probe(path)
    print(f"[reel_lab] {name}: {meta['width']}x{meta['height']} {meta['fps']:.2f}fps {meta['duration']:.1f}s")
    v = analyse_video(path, meta)
    a = analyse_audio(read_audio(path) if meta["has_audio"] else None, v["cuts_s"], meta["duration"])
    rep, md = summarise(name, meta, v, a)
    contact_sheet(v, od / "contact_sheet.jpg")
    timeline(v, a, od / "timeline.png", max(meta["duration"], 1e-3))
    (od / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    (od / "report.md").write_text(md, encoding="utf-8")
    (od / "style_fingerprint.json").write_text(json.dumps(fingerprint(rep), ensure_ascii=False, indent=2), encoding="utf-8")
    if llm:
        llm_pass(od / "contact_sheet.jpg", rep, od / "llm_analysis.md", model)
    print(f"  -> {od}/report.md")
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="video files or URLs")
    ap.add_argument("--out", default="build/reel_lab")
    ap.add_argument("--llm", action="store_true", help="also ask Claude to name techniques (needs ANTHROPIC_API_KEY; costs credits)")
    ap.add_argument("--model", default=os.environ.get("REEL_LAB_MODEL", "claude-sonnet-5-5"))
    a = ap.parse_args(argv)
    reps = [run(s, Path(a.out), a.llm, a.model) for s in a.inputs]
    if len(reps) > 1:  # side-by-side comparison
        rows = ["| video | cuts/10s | avg shot | canvas | stepping | grain | cut↔sound sync |", "|---|---|---|---|---|---|---|"]
        for r in reps:
            c = max(r["look"]["canvas_seconds"], key=r["look"]["canvas_seconds"].get) if r["look"]["canvas_seconds"] else "-"
            st = max(r["look"]["animation_step_seconds"], key=r["look"]["animation_step_seconds"].get) if r["look"]["animation_step_seconds"] else "-"
            rows.append(f"| {r['name']} | {r['pacing']['cuts_per_10s']} | {r['pacing']['avg_shot_s']} | {c} | {st} | {r['look']['grain']} | {r['audio'].get('cut_onset_sync')} |")
        (Path(a.out) / "compare.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(f"[reel_lab] comparison -> {a.out}/compare.md")


if __name__ == "__main__":
    main()
