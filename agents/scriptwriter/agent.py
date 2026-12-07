"""Scriptwriter agent: turns one research idea into a production brief."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.base import Agent, AgentResult
from ..core.brief import digest, validate_brief
from ..core.config import ROOT, channel_by_id
from ..core.llm import complete, parse_json, render_prompt

PROMPT = Path(__file__).with_name("prompt.md")
OUT_DIR = ROOT / "briefs" / "drafts"

# Flags a person must set after reading the draft. The writer never sets them to true.
HUMAN_FLAGS = ("rights_confirmed", "synthetic_media_reviewed")


class ScriptwriterAgent(Agent):
    name = "scriptwriter"

    def run_for_idea(self, cfg: dict, ideas_file: Path, index: int, provider: str = "manual", answer: Path | None = None) -> AgentResult:
        data = json.loads(Path(ideas_file).read_text(encoding="utf-8"))
        idea = data["ideas"][index]
        channel = channel_by_id(cfg, data["channel"])
        if answer:
            raw = Path(answer).read_text(encoding="utf-8")
        else:
            prompt = render_prompt(PROMPT, channel=channel["name"], channel_id=channel["id"], language=channel["language"], idea=json.dumps(idea, ensure_ascii=False, indent=2))
            raw = complete(prompt, provider, OUT_DIR / f"{channel['id']}-{index}.prompt.md")
        brief = parse_json(raw)
        brief.update(channel=channel["id"], language=channel["language"], kind=idea["kind"])
        brief.setdefault("sources", idea.get("sources", []))
        for flag in HUMAN_FLAGS:
            brief[flag] = False
        brief.setdefault("made_for_kids", None)
        validate_brief(brief, cfg)
        out = OUT_DIR / f"{channel['id']}-{digest(brief)[:10]}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
        return AgentResult(True, {"brief": str(out)}, [
            "Draft brief written. Read it, verify every fact against its source, then set rights_confirmed, synthetic_media_reviewed and made_for_kids yourself.",
        ])
