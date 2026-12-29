import shutil
import subprocess
import unittest
from pathlib import Path

from explainer.templates import registry

ROOT = Path(__file__).resolve().parents[1]


class PassTests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(registry()["blender:painterly_pass"]["params"]["seed"], 17)

    def test_twilight_cache_includes_base(self):
        import tempfile
        from unittest.mock import patch
        from explainer.engines import blender_engine
        self.assertIn("blender:dusk_wings", registry())
        with tempfile.TemporaryDirectory() as root, patch.object(blender_engine, "BLENDER", Path(root)):
            folder = Path(root) / "templates"
            folder.mkdir()
            base = folder / "painterly_pass.py"
            job = {"scene": {"template": "dusk_wings"}}
            base.write_text("old")
            before = blender_engine.scene_key(job)
            base.write_text("new")
            self.assertNotEqual(before, blender_engine.scene_key(job))

    @unittest.skipUnless(shutil.which("blender"), "Blender required")
    def test_seek_and_bypass(self):
        script = """
import sys
sys.path.insert(0, 'explainer/blender')
from render_scene import Ctx, lib, bpy
from templates import painterly_pass as shot
lib.reset(320, 180, 24, 'cycles', 1)
ctx = Ctx(dict(scene=dict(params=dict(haze=0,grain=0)), fps=24, frames=120))
shot.build(ctx)
def sample(t):
    shot.update(ctx,t)
    return [(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),
             [tuple(p.co) for s in o.data.splines for p in s.bezier_points]
             if o.type=='CURVE' else []) for o in bpy.context.scene.objects]
a = sample(1.6)
assert sample(4.5) != a
assert sample(1.6) == a
assert 'Pass mist' not in bpy.data.objects
assert 'Silver grain' not in bpy.data.images
lib.reset(180,320,24,'cycles',1)
from templates import dusk_wings as shot
ctx = Ctx(dict(scene=dict(params=dict(haze=0,grain=0)), fps=24, frames=120))
shot.build(ctx)
b = sample(0)
assert sample(3.0) != b
assert sample(0) == b
assert shot.flight(0)[0] < 0 < shot.flight(3)[0]
"""
        subprocess.run(["blender", "-b", "--factory-startup", "--python-exit-code", "1",
                        "--python-expr", script], cwd=ROOT, check=True)
