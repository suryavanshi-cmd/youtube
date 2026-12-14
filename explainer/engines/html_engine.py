"""Render html-engine scenes: headless Chrome draws each frame, ffmpeg encodes."""
from __future__ import annotations

import base64
import contextlib
import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import threading
from pathlib import Path

from ..paths import ROOT, ffmpeg_bin


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):  # noqa: D401
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


@contextlib.contextmanager
def serve(port: int = 0):
    """Serve the repo root over http (Chrome refuses @font-face from file://)."""
    handler = functools.partial(_Quiet, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer.request_queue_size = 128  # default 5 refuses connections when a frame sequence preloads
    with socketserver.ThreadingTCPServer(("127.0.0.1", port), handler) as httpd:
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        try:
            yield f"http://127.0.0.1:{httpd.server_address[1]}"
        finally:
            httpd.shutdown()


def _launch(pw):
    for kw in ({"channel": "chrome"}, {}):
        try:
            return pw.chromium.launch(args=["--disable-gpu-vsync", "--font-render-hinting=none"], **kw)
        except Exception:  # noqa: BLE001
            continue
    raise RuntimeError("No Chromium found. Run: python -m playwright install chromium")


def _encoder(out: Path, fps: int, w: int, h: int, scale: float, crf: int) -> subprocess.Popen:
    vf = f"scale={int(w * scale) // 2 * 2}:{int(h * scale) // 2 * 2}:flags=lanczos" if scale != 1 else "null"
    codec = os.environ.get("MX_VIDEO_CODEC", "libx264")
    vopts = ["-c:v", codec]
    if codec == "libx264":
        vopts += ["-preset", "medium", "-crf", str(crf)]
    elif codec == "h264_nvenc":
        vopts += ["-preset", "p5", "-cq", str(crf)]
    elif codec == "h264_videotoolbox":
        vopts += ["-q:v", "65"]
    cmd = [
        ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
        "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
        "-vf", vf, *vopts,
        "-pix_fmt", "yuv420p", "-r", str(fps), str(out),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render_scenes(brief_json: dict, timing: dict, indices: list[int], outdir: Path,
                  fps: int, scale: float = 1.0, quality: float = 0.92, crf: int = 17,
                  log=print) -> list[Path]:
    """Render the given html scene indices to outdir/NN.mp4. Returns paths."""
    from playwright.sync_api import sync_playwright

    ff = ffmpeg_bin()
    if not (shutil.which(ff) or Path(ff).is_file()):
        raise RuntimeError("ffmpeg not found")
    outdir.mkdir(parents=True, exist_ok=True)
    W, H = brief_json["format"]["width"], brief_json["format"]["height"]
    if W < 720 or H < 720 or W % 2 or H % 2:
        raise RuntimeError(f"html engine requires even dimensions >= 720px, got {W}x{H}")
    outs: list[Path] = []
    with serve() as base, sync_playwright() as pw:
        browser = _launch(pw)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"{base}/explainer/html/runtime.html?render=1")
        page.evaluate("() => window.MX_READY")
        page.evaluate("([b, t]) => MX.init(b, t)", [brief_json, timing])
        page.evaluate("() => MX.preload()")
        for i in indices:
            info = page.evaluate("(i) => MX.setup(i)", i)
            dur = float(info["dur"])
            n = max(1, round(dur * fps))
            out = outdir / f"{i + 1:02d}.mp4"
            enc = _encoder(out, fps, W, H, scale, crf)
            name = brief_json["scenes"][i]["name"]
            log(f"  [html] scene {i + 1} {name}: {n} frames")
            try:
                for f in range(n):
                    url = page.evaluate("([t, q]) => (MX.frame(t), MX.capture('image/jpeg', q))", [f / fps, quality])
                    enc.stdin.write(base64.b64decode(url.split(",", 1)[1]))
                    if errors:
                        raise RuntimeError(f"scene {i + 1} JS error: {errors[0]}")
            finally:
                enc.stdin.close()
                if enc.wait() != 0:
                    raise RuntimeError(f"ffmpeg failed encoding scene {i + 1}")
            outs.append(out)
        browser.close()
    return outs


def still(brief_json: dict, timing: dict | None, index: int, t: float, out: Path) -> Path:
    """One PNG frame for fast iteration (and for QA agents to look at)."""
    from playwright.sync_api import sync_playwright

    out.parent.mkdir(parents=True, exist_ok=True)
    W, H = brief_json["format"]["width"], brief_json["format"]["height"]
    with serve() as base, sync_playwright() as pw:
        browser = _launch(pw)
        page = browser.new_page(viewport={"width": W, "height": H})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"{base}/explainer/html/runtime.html?render=1")
        page.evaluate("() => window.MX_READY")
        page.evaluate("([b, tm]) => MX.init(b, tm)", [brief_json, timing])
        page.evaluate("() => MX.preload()")
        page.evaluate("(i) => MX.setup(i)", index)
        url = page.evaluate("(t) => (MX.frame(t), MX.capture('image/png'))", t)
        browser.close()
        if errors:
            raise RuntimeError("JS error: " + errors[0])
    out.write_bytes(base64.b64decode(url.split(",", 1)[1]))
    return out


def preview_server(brief_path: Path, port: int = 8765) -> None:
    """Interactive scrub/play preview in your browser."""
    rel = brief_path.resolve().relative_to(ROOT).as_posix()
    with serve(port) as base:
        print(f"Preview: {base}/explainer/html/runtime.html?brief=/{rel}")
        print("Ctrl+C to stop.")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)
