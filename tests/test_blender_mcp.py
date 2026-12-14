"""rust-blender-mcp integration (ADR 0012). No Blender or network needed."""
import json
import unittest
from pathlib import Path

from explainer import blender_mcp
from explainer.engines import blender_engine

ROOT = Path(__file__).resolve().parents[1]


class BlenderMcpTests(unittest.TestCase):
    def test_mcp_config_keeps_servers_and_adds_blender(self):
        servers = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]
        self.assertIn("sarvam-docs", servers)
        bl = servers["blender"]
        self.assertTrue(bl["command"].endswith("rust-blender-mcp"))
        self.assertEqual(bl["env"]["BMCP_EXEC"], "guarded")
        self.assertIn("Blender.app", bl["env"]["BLENDER_PATH"])

    def test_blend_job_saves_instead_of_rendering(self):
        bj = {"scenes": [{"template": "studio_chip", "params": {}}], "theme": {"bg": "#FFFFFF"},
              "format": {"width": 1080, "height": 1920}}
        out = Path("/tmp/x/scene_01_2.00.blend")
        job = blender_engine.blend_job(bj, 0, 2.0, 30, 5.0, out)
        self.assertEqual(job["save_blend"], str(out.resolve()))
        self.assertEqual(job["only_frame"], 61)
        self.assertEqual((job["width"], job["height"]), (1080, 1920))
        self.assertEqual(blender_engine.blend_job(bj, 0, 99.0, 30, 5.0, out)["only_frame"], 150)
        src = (ROOT / "explainer/blender/render_scene.py").read_text()
        self.assertIn("save_as_mainfile", src)

    def test_version_check(self):
        self.assertEqual(blender_mcp.parse_blender_version("Blender 5.2.5 LTS\n\tbuild date"), "5.2.5")
        self.assertIsNone(blender_mcp.parse_blender_version("nope"))
        self.assertTrue(blender_mcp.check_versions("5.2.5", "5.2.5")[0])
        self.assertFalse(blender_mcp.check_versions("5.3.1", "5.2.5")[0])
        self.assertFalse(blender_mcp.check_versions(None, "5.2.5")[0])
        self.assertTrue(blender_mcp.check_versions("5.2.5", None)[0])

    def test_pipeline_does_not_pick_user_applications_blender(self):
        # bpy stays the production renderer: ~/Applications/Blender.app is for the MCP only.
        self.assertEqual(blender_engine.MAC_APP, "/Applications/Blender.app/Contents/MacOS/Blender")


class HostLookTests(unittest.TestCase):
    def test_host_look_and_backdrop(self):
        from explainer.brief import Host
        h = Host()
        self.assertEqual((h.look, h.backdrop), ("flat", "none"))  # old briefs render as before
        h = Host(look="shaded", backdrop="circle", backdrop_color="#FFD43B")
        self.assertEqual(h.backdrop_color, "#FFD43B")
        with self.assertRaises(Exception):
            Host(backdrop_color="yellow")
        js = (ROOT / "explainer/html/runtime.js").read_text(encoding="utf-8")
        self.assertIn("h.look === 'shaded'", js)
        self.assertIn("h.backdrop === 'circle'", js)


if __name__ == "__main__":
    unittest.main()
