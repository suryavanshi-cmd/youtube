#!/usr/bin/env python3
"""CLI helper for TelegramMessenger/TinyASR word-level alignment and 3D lip-sync viseme export."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from explainer.tinyasr_align import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
