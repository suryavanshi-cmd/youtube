import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from agents.core.config import ROOT, load_config
from agents.core.state import Store

import subprocess

HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe")) and " drawtext " in subprocess.run(
    ["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout


def example_brief(name="original_story.json"):
    return json.loads((ROOT / "briefs" / "examples" / name).read_text(encoding="utf-8"))


class TempStudio(unittest.TestCase):
    """Fresh config copy, SQLite store and work folder per test."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.cfg = copy.deepcopy(load_config())
        self.store = Store(self.tmp / "studio.sqlite3")
        self.brief = example_brief()

    def tearDown(self):
        self._tmp.cleanup()

    def write_brief(self, brief=None, name="brief.json"):
        path = self.tmp / name
        path.write_text(json.dumps(brief or self.brief, ensure_ascii=False), encoding="utf-8")
        return path
