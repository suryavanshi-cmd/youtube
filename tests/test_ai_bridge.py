import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tools.ai_bridge import make_assets as ma


class AiBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_recipe_change_remakes(self):
        out = self.tmp / "a.png"
        out.write_bytes(b"x")
        ma.mark(out, ma.recipe_hash("image", "cat", "9:16"))
        self.assertTrue(ma.is_fresh(out, ma.recipe_hash("image", "cat", "9:16")))
        self.assertFalse(ma.is_fresh(out, ma.recipe_hash("image", "dog", "9:16")))

    def test_frames_need_full_count(self):
        d = self.tmp / "frames"
        d.mkdir()
        for k in range(1, 4):
            (d / f"{k:04d}.jpg").write_bytes(b"x")
        h = ma.recipe_hash("blender", "job")
        ma.mark(d, h)
        self.assertTrue(ma.is_fresh(d, h, 3))
        self.assertFalse(ma.is_fresh(d, h, 4))

    def test_unchanged_image_is_skipped_without_calling_tools(self):
        out = self.tmp / "assets" / "a.png"
        out.parent.mkdir()
        out.write_bytes(b"x")
        item = {"out": "assets/a.png", "prompt": "p", "aspect": "9:16"}
        ma.mark(out, ma.recipe_hash("image", "p", "9:16"))
        with mock.patch.object(ma, "gen_gemini") as g, mock.patch.object(ma, "gen_codex") as c:
            self.assertTrue(ma.make_image(self.tmp, item).startswith("skip"))
            g.assert_not_called()
            c.assert_not_called()

    def test_falls_back_to_codex_when_gemini_quota_is_out(self):
        item = {"out": "b.png", "prompt": "p"}

        def codex(prompt, aspect, out):
            out.write_bytes(b"png")
            return True, "codex"

        with mock.patch.object(ma, "gen_gemini", return_value=(False, "gemini quota reached")), \
                mock.patch.object(ma, "gen_codex", side_effect=codex):
            line = ma.make_image(self.tmp, item)
        self.assertIn("via codex", line)
        self.assertTrue(ma.is_fresh(self.tmp / "b.png", ma.recipe_hash("image", "p", "9:16")))

    def test_codex_image_recovered_from_generated_images(self):
        gen = self.tmp / "gen" / "sess"
        gen.mkdir(parents=True)
        out = self.tmp / "c.png"

        def fake_run(cmd, log, timeout):
            (gen / "img.png").write_bytes(b"png")
            return 1, "ERROR: You've hit your usage limit."

        with mock.patch.object(ma, "CODEX_IMAGES", self.tmp / "gen"), mock.patch.object(ma, "run", side_effect=fake_run):
            ok, note = ma.gen_codex("p", "9:16", out)
        self.assertTrue(ok)
        self.assertEqual(out.read_bytes(), b"png")

    def test_quota_detection(self):
        self.assertTrue(ma.quota_hit("RESOURCE_EXHAUSTED (code 429): Individual quota reached"))
        self.assertTrue(ma.quota_hit("You've hit your usage limit."))
        self.assertFalse(ma.quota_hit("all good"))

    def test_battery_manifest_points_at_real_files(self):
        vid = ma.ROOT / "explainers" / "phone-battery-80-ai"
        spec = json.loads((vid / "ai_assets.json").read_text())
        for it in spec["blender"]:
            self.assertTrue((vid / it["job"]).exists())


if __name__ == "__main__":
    unittest.main()
