"""Manim engine: schema, registry, scheduling math, clip normalisation + cache, optional real render."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from explainer import brief as B
from explainer.manim.plan import continuous_plan, static_plan
from explainer.paths import ROOT, ffmpeg_bin
from explainer.templates import registry

SERIES = ROOT / "explainers" / "zero-to-ai-06-chatgpt" / "brief.json"


def _brief_with_manim(params=None, template="kv_cache"):
    b = json.loads(SERIES.read_text(encoding="utf-8"))
    b["scenes"] = b["scenes"][:2]
    b["scenes"][1] = {"name": "KV", "engine": "manim", "template": template, "seconds": 3, "ost": "KV Cache",
                      "voiceover": "जुनं लक्षात ठेवायचं, नवं फक्त मोजायचं.",
                      "params": params if params is not None else {"tokens": ["मी", "शाळेत", "गेलो"]}}
    return b


class ManimEngineTests(unittest.TestCase):
    def test_manim_templates_registered_with_files(self):
        keys = [k for k in registry() if k.startswith("manim:")]
        self.assertGreaterEqual(len(keys), 4)
        for k in keys:
            src = (ROOT / "explainer" / "manim" / "templates" / f"{k.split(':')[1]}.py").read_text(encoding="utf-8")
            self.assertIn("class Template(MX)", src, k)
            self.assertNotIn("random.", src, f"{k}: rendering must be a pure function of time")

    def test_brief_accepts_manim_scene_with_devanagari(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "brief.json"
            p.write_text(json.dumps(_brief_with_manim(), ensure_ascii=False), encoding="utf-8")
            b = B.load(p)
        self.assertEqual(b.scenes[1].engine, "manim")

    def test_unknown_manim_template_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "brief.json"
            p.write_text(json.dumps(_brief_with_manim(template="nope"), ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                B.load(p)

    def test_part12_generator_brief_validates_once_confirmed(self):
        from factory.series import zero_to_ai_12 as gen
        b = gen.build()
        self.assertFalse(b["rights_confirmed"])  # stays a draft until the owner says yes
        b["rights_confirmed"] = b["synthetic_media_reviewed"] = True
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "brief.json"
            p.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
            brief = B.load(p)
        engines = [s.engine for s in brief.scenes]
        self.assertGreaterEqual(engines.count("manim"), 4)
        self.assertLessEqual(sum(s.seconds for s in brief.scenes), brief.format.max_seconds)

    def test_static_batching_waits_for_longest(self):
        plan, span = static_plan([3, 8, 4, 6, 2, 5, 7, 3], 4)
        self.assertEqual(span, 8 + 7)
        self.assertTrue(all(st in (0, 8) for _, st, _, _ in plan))

    def test_continuous_batching_never_slower(self):
        for lens in ([3, 8, 4, 6, 2, 5, 7, 3], [5, 5, 5, 5], [1, 9, 1, 9, 1, 9]):
            _, s = static_plan(lens, 2)
            plan, c = continuous_plan(lens, 2)
            self.assertLessEqual(c, s)
            for lane in range(2):  # no overlap within a lane
                spans = sorted((st, st + ln) for ln_, st, ln, _ in plan if ln_ == lane)
                self.assertTrue(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])))

    def test_render_normalises_frames_and_caches(self):
        from explainer.engines import manim_engine
        bj = _brief_with_manim()
        bj["id"] = "_test_manim"
        tm = {"scenes": [{"seconds": 1.0, "words": [], "cues": []}, {"seconds": 1.5, "words": [], "cues": []}]}
        calls = []

        def fake_run(job):
            calls.append(job)
            out = Path(job["out"])
            out.mkdir(parents=True, exist_ok=True)
            src = out / "scene.mp4"  # deliberately shorter + smaller than asked
            subprocess.run([ffmpeg_bin(), "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                            "color=c=white:s=270x480:r=30:d=0.8", "-pix_fmt", "yuv420p", str(src)], check=True)
            return src

        with tempfile.TemporaryDirectory() as td, \
                mock.patch.object(manim_engine, "build_dir", lambda i: Path(td) / i), \
                mock.patch.object(manim_engine, "_run", side_effect=fake_run):
            outdir = Path(td) / "scenes"
            manim_engine.render_scenes(bj, tm, [1], outdir, 30, scale=0.5, log=lambda *a: None)
            out = outdir / "02.mp4"
            probe = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                    "-show_entries", "stream=nb_read_frames,width,height,pix_fmt",
                                    "-of", "json", str(out)], capture_output=True, text=True, check=True)
            st = json.loads(probe.stdout)["streams"][0]
            self.assertEqual((int(st["nb_read_frames"]), st["width"], st["height"]), (45, 1080, 1920))
            self.assertEqual(st["pix_fmt"], "yuvj420p")
            self.assertEqual(calls[0]["index"], 1)
            self.assertEqual(calls[0]["width"], 540)
            manim_engine.render_scenes(bj, tm, [1], outdir, 30, scale=0.5, log=lambda *a: None)
            self.assertEqual(len(calls), 1, "unchanged scene must be reused from cache")

    def test_real_render_when_manim_available(self):
        from explainer.engines import manim_engine
        try:
            manim_engine.find_manim_python()
        except RuntimeError:
            self.skipTest("manim not installed")
        if not shutil.which("ffprobe"):
            self.skipTest("ffprobe missing")
        bj = _brief_with_manim()
        tm = {"scenes": [{"seconds": 1.0}, {"seconds": 2.0, "words": [], "cues": []}]}
        with tempfile.TemporaryDirectory() as td:
            out = manim_engine.still(bj, tm, 1, 1.9, Path(td) / "s.png", scale=0.25)
            self.assertGreater(out.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
