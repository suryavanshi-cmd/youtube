import json
import tempfile
import unittest
import wave
from pathlib import Path

from explainer import brief as B
from explainer import captions, music
from explainer.paths import ROOT
from explainer.templates import registry

EXAMPLE = ROOT / "explainers" / "archive-learning-rules" / "brief.json"
ARCHIVE = ["archive_type", "archive_sketch", "archive_thermal", "archive_pixels", "archive_duo"]


class ArchiveStyleTests(unittest.TestCase):
    def test_templates_registered(self):
        idx = json.loads((ROOT / "explainer/html/templates/index.json").read_text())
        reg = registry()
        for name in ARCHIVE:
            with self.subTest(name=name):
                self.assertIn(name, idx)
                self.assertIn(f"html:{name}", reg)
                self.assertTrue((ROOT / f"explainer/html/templates/{name}.js").exists())

    def test_example_brief_valid(self):
        b = B.load(EXAMPLE)
        self.assertEqual(b.theme.style, "archive")
        self.assertEqual(b.music.mood, "lofi")
        self.assertLessEqual(b.planned_seconds(), b.format.max_seconds)
        self.assertTrue(all(s.template.startswith("archive_") for s in b.scenes))

    def test_old_styles_still_default(self):
        self.assertEqual(B.Theme().style, "neon")
        self.assertEqual(B.Music().mood, "pulse")

    def test_archive_captions_use_sticker_box(self):
        b = B.load(EXAMPLE)
        tm = {"scenes": [{"start": 0.0, "seconds": 3.0, "words": [{"text": "नमस्कार", "start": 0.2, "end": 0.8}]}] + [
            {"start": 3.0 + i, "seconds": 1.0, "words": []} for i in range(len(b.scenes) - 1)], "total": 3.0 + len(b.scenes) - 1}
        with tempfile.TemporaryDirectory() as d:
            out = captions.build(b, tm, Path(d) / "c.ass").read_text(encoding="utf-8")
        cap = next(ln for ln in out.splitlines() if ln.startswith("Style: Cap,"))
        self.assertEqual(cap.split(",")[15], "3")  # BorderStyle 3 = opaque box
        self.assertNotIn("Kalam", out)

    def test_lofi_and_archive_sfx_render(self):
        with tempfile.TemporaryDirectory() as d:
            out = music.render(6.0, [2.0, 4.0], Path(d) / "m.wav", 86, "C major", "lofi",
                               sfx=[(0.5, "scribble"), (1.0, "paper"), (2.5, "shutter"), (3.0, "thud")])
            with wave.open(str(out)) as w:
                self.assertEqual(w.getnchannels(), 2)
                self.assertGreater(w.getnframes(), 5 * w.getframerate())

    def test_cue_accepts_new_sfx(self):
        for k in ("scribble", "paper", "shutter", "thud"):
            self.assertEqual(B.Cue(id="x", word="w", sfx=k).sfx, k)


if __name__ == "__main__":
    unittest.main()
