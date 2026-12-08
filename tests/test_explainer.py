import json
import tempfile
import unittest
from pathlib import Path

from explainer import brief as B
from explainer import captions, music
from explainer.paths import ROOT
from explainer.templates import registry
from explainer.tts import align_to_text, estimate_words, planned_timing

EXAMPLE = ROOT / "explainers" / "zero-to-ai" / "brief.json"


class ExplainerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_valid(self):
        b = B.load(EXAMPLE)
        self.assertEqual(B.check_channel(b)[0:0], [])
        self.assertLessEqual(b.planned_seconds(), b.format.max_seconds)

    def test_templates_have_files(self):
        idx = json.loads((ROOT / "explainer/html/templates/index.json").read_text())
        for key in registry():
            eng, name = key.split(":")
            if eng == "html":
                self.assertIn(name, idx)
                self.assertTrue((ROOT / f"explainer/html/templates/{name}.js").exists(), key)
            else:
                self.assertTrue((ROOT / f"explainer/blender/templates/{name}.py").exists(), key)
        self.assertEqual(sorted(idx), sorted(k.split(":")[1] for k in registry() if k.startswith("html:")))

    def test_cartoon_example_valid(self):
        b = B.load(ROOT / "explainers" / "gpu-deep-dive" / "brief.json")
        self.assertEqual(b.theme.style, "cartoon")
        self.assertTrue(b.host.enabled)
        tm = planned_timing(b)
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, tm, Path(td) / "c.ass").read_text(encoding="utf-8")
            self.assertIn("Style: Cap,Baloo 2 ExtraBold", ass)
            self.assertIn("Style: OST,Kalam", ass)
            wav = music.render(5.0, [2.5], Path(td) / "p.wav", 108, "C major", "playful")
            self.assertTrue(wav.exists())

    def test_sarvam_provider_parses_audio(self):
        import base64, io, os, wave
        from unittest import mock
        from explainer import tts
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b"\x00\x00" * 22050)
        fake = {"audios": [base64.b64encode(buf.getvalue()).decode()]}
        b = B.load(ROOT / "explainers" / "fastest-cpu-gpu-2026" / "brief.json")
        self.assertEqual(b.voice.provider, "sarvam")
        with tempfile.TemporaryDirectory() as td, mock.patch.dict(os.environ, {"SARVAM_API_KEY": "x"}), \
                mock.patch.object(tts, "_post_json", return_value=fake) as post:
            out = Path(td) / "a.wav"
            tts.sarvam("नमस्कार", b.voice, out)
            body = post.call_args[0][1]
            self.assertEqual(body["target_language_code"], "mr-IN")
            self.assertEqual(body["speaker"], "shubh")
            self.assertAlmostEqual(tts.probe_seconds(out), 1.0, places=1)

    def test_claude_code_layout(self):
        import os, re
        settings = json.loads((ROOT / ".claude/settings.json").read_text())
        self.assertIn("PreToolUse", settings["hooks"])
        for h in (ROOT / ".claude/hooks").glob("*.sh"):
            self.assertTrue(os.access(h, os.X_OK), h)
        for a in (ROOT / ".claude/agents").glob("*.md"):
            head = a.read_text(encoding="utf-8").split("---")[1]
            self.assertRegex(head, r"\nname: [a-z-]+")
            self.assertIn("description:", head)
        for sk in (ROOT / ".claude/skills").iterdir():
            text = (sk / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---"), sk)
            self.assertLess(len(text.splitlines()), 500, sk)
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(claude.startswith("@AGENTS.md"))
        for f in ("CLAUDE.md", "AGENTS.md", "explainer/CLAUDE.md", "factory/CLAUDE.md"):
            self.assertLess(len((ROOT / f).read_text(encoding="utf-8").splitlines()), 200, f)
        self.assertIn("Stop", settings["hooks"])
        json.loads((ROOT / ".mcp.json").read_text())
        for spec in (ROOT / "specs").glob("[0-9][0-9][0-9]-*/spec.md"):
            if not spec.parent.name.startswith("000"):
                self.assertRegex(spec.read_text(encoding="utf-8"), r"\*\*AC-1\b", spec)
        for adr in (ROOT / "docs/decisions").glob("[0-9][0-9][0-9][0-9]-*.md"):
            self.assertIn("## Confirmation", adr.read_text(encoding="utf-8"), adr)
        for r in (ROOT / ".claude/rules").glob("*.md"):
            t = r.read_text(encoding="utf-8")
            if t.startswith("---"):
                self.assertIn("paths:", t.split("---")[1], r)

    def test_all_example_briefs_valid(self):
        for p in sorted((ROOT / "explainers").glob("*/brief.json")):
            B.load(p)

    def test_blender_rejects_devanagari(self):
        d = json.loads(json.dumps(self.data))
        d["scenes"][3]["params"]["label"] = "संगणक"
        with self.assertRaises(Exception):
            B.Brief.model_validate(d)

    def test_factual_needs_sources(self):
        d = dict(self.data, sources=[])
        with self.assertRaises(Exception):
            B.Brief.model_validate(d)

    def test_word_timing(self):
        w = estimate_words("फक्त शून्य आणि एक", 2.0)
        self.assertEqual(len(w), 4)
        self.assertAlmostEqual(w[-1]["end"], 2.0, places=2)
        al = align_to_text("एआय, शिकते!", [{"text": "एआय", "start": 0.1, "end": 0.5}], 1.0)
        self.assertEqual(al[0]["start"], 0.1)
        self.assertGreater(al[1]["end"], al[1]["start"])

    def test_captions_and_music(self):
        b = B.load(EXAMPLE)
        tm = planned_timing(b)
        for sc, s in zip(tm["scenes"], b.scenes):
            sc["words"] = estimate_words(s.voiceover, sc["seconds"] - 0.5, 0.15)
        with tempfile.TemporaryDirectory() as td:
            ass = captions.build(b, tm, Path(td) / "c.ass").read_text(encoding="utf-8")
            self.assertIn("Style: Cap,Mukta Bold", ass)
            self.assertIn("\\kf", ass)
            wav = music.render(6.0, [2.0, 4.0], Path(td) / "m.wav")
            self.assertGreater(wav.stat().st_size, 48000 * 4 * 5)


if __name__ == "__main__":
    unittest.main()
