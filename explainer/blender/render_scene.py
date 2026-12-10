"""Blender entry point. Usage (called by explainer/engines/blender_engine.py):

    blender -b --factory-startup -P render_scene.py -- job.json
    python render_scene.py -- job.json          # with the `bpy` pip module

job.json: {scene:{template,params,...}, theme, frames, fps, width, height, samples, out, only_frame?}
Env: MX_BLENDER_ENGINE=eevee|cycles (default eevee, auto-falls back to cycles).
"""
import importlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import lib  # noqa: E402

DEFAULT_THEME = {"bg": "#05070D", "primary": "#00D4FF", "accent": "#FF6B00", "good": "#3DFFA2", "text": "#F4F6FB"}


class Ctx:
    def __init__(self, job):
        self.job = job
        self.params = job["scene"].get("params", {})
        self.theme = {**DEFAULT_THEME, **(job.get("theme") or {})}
        self.fps = job["fps"]
        self.frames = job["frames"]
        self.dur = self.frames / self.fps
        self.cues = job.get("cues", [])
        self._cue_map = {c["id"]: c for c in self.cues}
        self.state = {}

    def cue(self, cue_id):
        return self._cue_map.get(cue_id)

    def cue_prog(self, cue_id, t, dur=0.45):
        c = self._cue_map.get(cue_id)
        if not c or t < c["t"]:
            return 0.0
        return min(1.0, (t - c["t"]) / max(1e-6, dur))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    job = json.load(open(argv[0], encoding="utf-8"))
    os.makedirs(job["out"], exist_ok=True)
    tpl = importlib.import_module("templates." + job["scene"]["template"])
    engine = os.environ.get("MX_BLENDER_ENGINE", "eevee")

    def setup(eng):
        lib.reset(job["width"], job["height"], job["fps"], eng, job.get("samples"))
        ctx = Ctx(job)
        lib.world_color(ctx.theme["bg"], 1.0)
        tpl.build(ctx)
        lib.bloom(**getattr(tpl, "BLOOM", {}))  # studio_* templates keep bloom off the white floor
        return ctx

    ctx = setup(engine)
    if job.get("save_blend"):
        # Freeze the scene at one moment and save it, for inspection in Blender (rust-blender-mcp, ADR 0009).
        f = int(job.get("only_frame") or 1)
        bpy.context.scene.frame_set(f)
        tpl.update(ctx, (f - 1) / ctx.fps)
        bpy.ops.wm.save_as_mainfile(filepath=job["save_blend"], check_existing=False)
        print("MX_DONE", flush=True)
        return
    stride = max(1, int(job.get("stride", 1)))
    frames = [job["only_frame"]] if job.get("only_frame") else range(1, ctx.frames + 1, stride)
    sc = bpy.context.scene
    t0 = time.time()
    for i, f in enumerate(frames):
        sc.frame_set(f)
        tpl.update(ctx, (f - 1) / ctx.fps)
        sc.render.filepath = os.path.join(job["out"], f"f_{(f - 1) // stride + 1:04d}.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            if engine != "cycles" and i == 0:
                print("MX_WARN EEVEE failed (", e, ") -> falling back to Cycles")
                engine = "cycles"
                ctx = setup(engine)
                sc = bpy.context.scene
                sc.frame_set(f)
                tpl.update(ctx, (f - 1) / ctx.fps)
                sc.render.filepath = os.path.join(job["out"], f"f_{(f - 1) // stride + 1:04d}.png")
                bpy.ops.render.render(write_still=True)
            else:
                raise
        if i % 30 == 0:
            print(f"MX_PROGRESS {i + 1}/{len(frames)} {time.time() - t0:.1f}s", flush=True)
    print("MX_DONE", flush=True)


if __name__ == "__main__":
    main()
