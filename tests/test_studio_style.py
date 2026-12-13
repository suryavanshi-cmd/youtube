"""Studio style: realistic Blender scenes (docs/styles/STUDIO_STYLE.md, ADR 0007)."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from explainer import brief as B
from explainer.engines import blender_engine
from explainer.paths import BLENDER, ROOT
from explainer.templates import registry

STUDIO = ["studio_gate", "studio_switch", "studio_chip", "studio_pc"]
BENCH = ROOT / "explainers" / "studio-benchmark-15s" / "brief.json"
EP2 = ROOT / "explainers" / "zero-to-ai-02-logic-gates" / "brief.json"
HAS_BPY = importlib.util.find_spec("bpy") is not None


def _job(params=None, template="studio_gate"):
    return {"scene": {"name": "AND", "engine": "blender", "template": template, "seconds": 5, "ost": "", "voiceover": "x",
                      "params": params or {"gate": "AND"}},
            "theme": {}, "frames": 30, "fps": 30, "width": 108, "height": 192, "cues": [], "samples": None,
            "stride": 1, "out": "/tmp/a"}


class StudioStyleTests(unittest.TestCase):
    def test_templates_registered(self):
        reg = registry()
        for name in STUDIO:
            with self.subTest(name=name):
                self.assertIn(f"blender:{name}", reg)
                self.assertTrue((BLENDER / "templates" / f"{name}.py").exists())

    def test_briefs_validate_with_latin_only_blender_params(self):
        for path in (BENCH, EP2):
            with self.subTest(path=path.parent.name):
                b = B.load(path)  # also enforces "no Devanagari in blender params"
                self.assertTrue(any(s.engine == "blender" and s.template.startswith("studio_") for s in b.scenes))
                self.assertLessEqual(b.planned_seconds(), b.format.max_seconds)

    def test_benchmark_is_fifteen_seconds(self):
        self.assertEqual(B.load(BENCH).planned_seconds(), 15.0)

    def test_scene_key_is_content_addressed(self):
        a, b = _job(), _job()
        b["out"] = "/elsewhere"
        self.assertEqual(blender_engine.scene_key(a), blender_engine.scene_key(b))  # output path is not content
        self.assertNotEqual(blender_engine.scene_key(a), blender_engine.scene_key(_job({"gate": "OR"})))
        base = blender_engine.scene_key(a)
        for var, val in (("MX_BLENDER_ENGINE", "cycles"), ("MX_RENDER_PROFILE", "final")):
            with mock.patch.dict(os.environ, {var: val}):
                self.assertNotEqual(base, blender_engine.scene_key(_job()), var)

    def test_unchanged_scene_is_not_rendered_again(self):
        bj = {"id": "_studio_cache_test", "theme": {}, "format": {"width": 108, "height": 192},
              "scenes": [_job()["scene"], _job({"gate": "OR"})["scene"]]}
        tm = {"scenes": [{"seconds": 1.0, "cues": []}, {"seconds": 1.0, "cues": []}]}
        runs = []

        def fake_run(job, log=print):
            runs.append(job["scene"]["params"]["gate"])

        def fake_ffmpeg(cmd, check=True):
            Path(cmd[-1]).write_bytes(b"mp4-" + cmd[-1].encode())

        with tempfile.TemporaryDirectory() as d, mock.patch.object(blender_engine, "_run", fake_run), \
                mock.patch.object(blender_engine.subprocess, "run", fake_ffmpeg), \
                mock.patch.object(blender_engine, "build_dir", lambda _id: Path(d) / "b"):
            out = Path(d) / "scenes"
            blender_engine.render_scenes(bj, tm, [0, 1], out, 30, log=lambda *_: None)
            self.assertEqual(runs, ["AND", "OR"])
            self.assertFalse(list(out.glob(".*.tmp.mp4")))  # atomic rename left no temp files
            blender_engine.render_scenes(bj, tm, [0, 1], out, 30, log=lambda *_: None)
            self.assertEqual(runs, ["AND", "OR"])  # both cached
            bj["scenes"][1]["params"] = {"gate": "XOR"}
            blender_engine.render_scenes(bj, tm, [0, 1], out, 30, log=lambda *_: None)
            self.assertEqual(runs, ["AND", "OR", "XOR"])  # only the changed scene re-rendered
            (out / "01.mp4").write_bytes(b"overwritten by another engine")
            blender_engine.render_scenes(bj, tm, [0], out, 30, log=lambda *_: None)
            self.assertEqual(runs[-1], "AND")  # size guard catches a foreign NN.mp4

    def test_blender_scale_env_renders_fewer_pixels_and_keeps_output_size(self):
        bj = {"id": "t", "format": {"width": 1080, "height": 1920}, "theme": {}, "scenes": [_job()["scene"]]}
        tm = {"scenes": [{"seconds": 1.0, "cues": []}]}
        jobs, cmds = [], []

        def fake_ffmpeg(cmd, check=True):
            cmds.append(cmd)
            Path(cmd[-1]).write_bytes(b"x" * (len(cmds) + 10))

        with tempfile.TemporaryDirectory() as d, mock.patch.object(blender_engine, "_run", lambda j, log=print: jobs.append(j)), \
                mock.patch.object(blender_engine.subprocess, "run", fake_ffmpeg), \
                mock.patch.object(blender_engine, "build_dir", lambda _id: Path(d) / "b"):
            out = Path(d) / "scenes"
            blender_engine.render_scenes(bj, tm, [0], out, 30, log=lambda *_: None)
            with mock.patch.dict(os.environ, {"MX_BLENDER_SCALE": "0.5"}):
                blender_engine.render_scenes(bj, tm, [0], out, 30, log=lambda *_: None)  # new key -> re-render
        self.assertEqual([(j["width"], j["height"]) for j in jobs], [(1080, 1920), (540, 960)])
        vf = cmds[-1][cmds[-1].index("-vf") + 1]
        self.assertIn("scale=1080:1920", vf)  # upscaled back to the brief's size
        self.assertIn("yuvj420p", cmds[-1])  # same full-range format as html clips (concat hang fix)

    @unittest.skipUnless(HAS_BPY, "needs the bpy module (pip install bpy==5.2.*)")
    def test_truth_tables(self):
        code = ("import sys; sys.path.insert(0, %r); sys.path.insert(0, %r)\n"
                "from templates import studio_gate as g\n"
                "rows = [(0,0),(0,1),(1,0),(1,1)]\n"
                "print([[g.GATES[k](a,b) for a,b in rows] for k in ('AND','OR','XOR','ADDER')], [g.GATES['NOT'](a,0) for a in (0,1)])"
                % (str(BLENDER), str(BLENDER / "templates")))
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(out, "[[(0,), (0,), (0,), (1,)], [(0,), (1,), (1,), (1,)], [(0,), (1,), (1,), (0,)], "
                              "[(0, 0), (1, 0), (1, 0), (0, 1)]] [(1,), (0,)]")

    @unittest.skipUnless(HAS_BPY, "needs the bpy module (pip install bpy==5.2.*)")
    def test_every_studio_template_renders_a_frame(self):
        with tempfile.TemporaryDirectory() as d:
            for name, params in (("studio_gate", {"gate": "adder"}), ("studio_switch", {}), ("studio_chip", {"count_to": 1000}),
                                 ("studio_pc", {"focus": "flow"})):
                with self.subTest(name=name):
                    job = _job(params, name)
                    job.update(out=str(Path(d) / name), only_frame=20)
                    jp = Path(d) / f"{name}.json"
                    jp.write_text(json.dumps(job))
                    env = {**os.environ, "MX_RENDER_PROFILE": "draft"}
                    res = subprocess.run([sys.executable, str(BLENDER / "render_scene.py"), "--", str(jp)],
                                         capture_output=True, text=True, env=env)
                    self.assertIn("MX_DONE", res.stdout, res.stderr[-2000:])
                    self.assertEqual(len(list((Path(d) / name).glob("f_*.png"))), 1)


if __name__ == "__main__":
    unittest.main()
