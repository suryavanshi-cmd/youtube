"""Tests for the Good Teacher 10x 3D Animation & Cinematic Studio (Spec 003 / ADR 0009)."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from explainer import audit, bob_bridge, brief, pro_edit, templates, tinyasr_align, tts
from explainer.paths import BLENDER, ROOT
from factory.topics import good_teacher
from studio import orchestrator

HAS_BPY = importlib.util.find_spec("bpy") is not None


class GoodTeacherStudioTests(unittest.TestCase):
    def test_ac1_good_teacher_channel_registered_disabled_by_default(self):
        cfg = json.loads((ROOT / "factory" / "channels.json").read_text(encoding="utf-8"))
        chans = {c["id"]: c for c in cfg["channels"]}
        self.assertIn("good_teacher", chans)
        gt = chans["good_teacher"]
        self.assertFalse(gt["enabled"])
        self.assertEqual(gt["secret_prefix"], "GOOD_TEACHER")
        self.assertEqual(gt["platforms"], ["youtube", "instagram"])

    def test_ac2_three_good_teacher_registered_indexed_and_pure(self):
        reg = templates.registry()
        self.assertIn("html:three_good_teacher", reg)
        self.assertIn("html:gt_minimal_codist", reg)
        idx = json.loads((ROOT / "explainer" / "html" / "templates" / "index.json").read_text(encoding="utf-8"))
        self.assertIn("three_good_teacher", idx)
        self.assertIn("gt_minimal_codist", idx)
        for fname in ("three_good_teacher.js", "gt_minimal_codist.js"):
            js_path = ROOT / "explainer" / "html" / "templates" / fname
            self.assertTrue(js_path.is_file(), fname)
            src = js_path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\bDate\.now\s*\(", src), fname)
            self.assertIsNone(re.search(r"\bMath\.random\s*\(", src), fname)

    def test_ac3_blender_npr_templates_registered_and_render(self):
        reg = templates.registry()
        for name in ("gt_mentor_stage", "gt_metaphor_3d"):
            self.assertIn(f"blender:{name}", reg)
            self.assertTrue((BLENDER / "templates" / f"{name}.py").is_file())
        if not HAS_BPY:
            self.skipTest("bpy not installed")
        with tempfile.TemporaryDirectory() as td:
            for tpl, params in (
                ("gt_mentor_stage", {"world": "obsidian", "label": "1% DAILY", "metric": "37.7x"}),
                ("gt_metaphor_3d", {"mode": "scale", "world": "editorial", "label": "LEVERAGE"}),
            ):
                with self.subTest(tpl=tpl):
                    out_dir = Path(td) / tpl
                    job = {
                        "scene": {"name": tpl, "engine": "blender", "template": tpl, "seconds": 3.0, "params": params},
                        "theme": {}, "frames": 60, "fps": 30, "width": 180, "height": 320,
                        "cues": [], "samples": None, "stride": 1, "only_frame": 24, "out": str(out_dir),
                    }
                    jp = Path(td) / f"{tpl}.json"
                    jp.write_text(json.dumps(job), encoding="utf-8")
                    env = {**os.environ, "MX_RENDER_PROFILE": "draft"}
                    res = subprocess.run([sys.executable, str(BLENDER / "render_scene.py"), "--", str(jp)],
                                         capture_output=True, text=True, env=env)
                    self.assertIn("MX_DONE", res.stdout, res.stderr[-1500:])
                    self.assertEqual(len(list(out_dir.glob("f_*.png"))), 1)

    def test_ac4_bob_bridge_validates_bundled_pipes(self):
        st = bob_bridge.status()
        self.assertGreaterEqual(len(st["bundled_pipes"]), 4)
        for pipe in sorted(bob_bridge.DEFAULT_PIPES_DIR.glob("*.pipe")):
            rep = bob_bridge.eval_pipe(pipe)
            self.assertTrue(rep["ok"], f"{pipe.name}: {rep}")
            self.assertTrue(rep["static"]["has_camera"], pipe.name)
            self.assertGreaterEqual(len(rep["static"]["parts"]), 3, pipe.name)
        self.assertIn("box(", bob_bridge.fetch_spec())

    def test_ac5_tinyasr_align_and_tts_wiring(self):
        self.assertEqual(tinyasr_align.model_for_language("en"), "en-es-it-pt")
        self.assertEqual(tinyasr_align.model_for_language("hi"), "hi-mr-ur")
        self.assertEqual(tinyasr_align.model_for_language("mr"), "hi-mr-ur")

        sample_words = [
            {"text": "Leverage", "start": 0.10, "end": 0.55},
            {"text": "compounds", "start": 0.60, "end": 1.15},
        ]
        # Verify real tinyasr 0.2.0 `pieces` JSON schema normalization
        normed = tinyasr_align._normalize_words({"text": "Leverage compounds", "pieces": [{"language": "en", "words": sample_words}]})
        self.assertEqual(len(normed), 2)
        self.assertEqual(normed[0]["text"], "Leverage")
        self.assertEqual(normed[1]["end"], 1.15)
        visemes = tinyasr_align.words_to_visemes(sample_words, fps=30)
        self.assertGreaterEqual(len(visemes), 2)
        self.assertTrue(all(v["viseme"] in ("A", "E", "O", "M") for v in visemes))

        # Verify tts.forced_align routes cleanly to tinyasr when MX_ALIGNER=tinyasr
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "vo.wav"
            wav.write_bytes(b"RIFF")
            with mock.patch.dict(os.environ, {"MX_ALIGNER": "tinyasr"}), \
                    mock.patch.object(tinyasr_align, "align_wav", return_value=sample_words) as mocked:
                got = tts.forced_align(wav, "Leverage compounds", "en")
                mocked.assert_called_once()
                self.assertEqual(got, sample_words)

    def test_ac6_good_teacher_briefs_validate_and_pro_edit_scores_high(self):
        with tempfile.TemporaryDirectory() as td:
            for ep in good_teacher.EPISODES:
                p = good_teacher.write_episode(ep, out_root=Path(td))
                b = brief.load(p)
                self.assertFalse(b.host.enabled)
                self.assertTrue(b.theme.fx.enabled)
                rep = audit.audit_brief(b)
                self.assertTrue(rep["ok"], rep)
                self.assertEqual(rep["warnings"], [], f"{ep} warnings: {rep['warnings']}")
                self.assertGreaterEqual(rep["retention_score"], 95, rep)
                pro = pro_edit.audit_pro_hooks(b)
                self.assertTrue(pro["ok"], pro)
                self.assertGreaterEqual(pro["pro_hook_score"], 95, pro)
                self.assertEqual(pro["engines"], ["blender", "html"])

        flt = pro_edit.build_grade_filter("good_teacher_cinematic")
        self.assertIn("colorbalance=", flt)
        self.assertIn("noise=", flt)
        self.assertIn("vignette=", flt)

    def test_ac7_unified_20_department_studio_skills_and_selective_routing(self):
        skills_cfg = json.loads((ROOT / ".agents" / "skills.json").read_text(encoding="utf-8"))
        self.assertIn({"path": "studio/agents"}, skills_cfg["entries"])

        reg = orchestrator.load_registry()
        self.assertGreaterEqual(len(reg["departments"]), 21)
        total_roles = sum(len(d["roles"]) for d in reg["departments"])
        self.assertGreaterEqual(total_roles, 250)

        for dept in reg["departments"]:
            sp = ROOT / dept["skill_path"]
            self.assertTrue(sp.is_file(), f"missing skill: {sp}")
            text = sp.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---"), sp)
            front = text.split("---")[1]
            self.assertIn("name: studio-", front)
            self.assertIn("description:", front)
            self.assertLess(len(text.splitlines()), 250, sp)

        # Selective routing should activate ONLY matching departments (not all 20)
        routed = orchestrator.route_prompt("fix rim lighting and TinyASR word alignment")
        self.assertLess(routed["activated_count"], 10)
        ids = {d["id"] for d in routed["departments"]}
        self.assertIn("10-lighting", ids)
        self.assertIn("15-audio-music-voice", ids)

        # xQcow1 meta-prompt translator produces Anchor + Delta + Scope-Lock
        plan = orchestrator.xqc_translate_prompt("HOOK IT make the 3D leverage scale punch harder with TinyASR sync")
        self.assertEqual(plan["xqc_verb"], "HOOK IT")
        self.assertGreaterEqual(len(plan["technical_deltas"]), 2)
        self.assertGreaterEqual(len(plan["scope_lock"]), 2)


if __name__ == "__main__":
    unittest.main()
