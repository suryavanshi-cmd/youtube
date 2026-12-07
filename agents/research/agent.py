"""Research agent: turns a channel's topic into cited, original video ideas."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from ..core.base import Agent, AgentResult, GateError
from ..core.config import ROOT, channel_by_id
from ..core.llm import complete, parse_json, render_prompt

PROMPT = Path(__file__).with_name("prompt.md")
OUT_DIR = ROOT / "briefs" / "ideas"


def validate_ideas(ideas) -> list[dict]:
    if isinstance(ideas, dict):
        ideas = ideas.get("ideas")
    if not isinstance(ideas, list) or not 1 <= len(ideas) <= 10:
        raise GateError("Research must return 1–10 ideas")
    for idea in ideas:
        for key in ("title", "angle", "hook"):
            if not isinstance(idea.get(key), str) or not idea[key].strip():
                raise GateError(f"Idea missing {key}")
        if idea.get("kind") not in {"fiction", "factual"}:
            raise GateError("Idea kind must be fiction or factual")
        sources = idea.get("sources", [])
        if any(not isinstance(s, str) or not s.startswith("https://") for s in sources):
            raise GateError("Idea sources must be HTTPS URLs")
        if idea["kind"] == "factual" and not sources:
            raise GateError(f"Factual idea '{idea['title']}' needs sources")
    return ideas


class ResearchAgent(Agent):
    name = "research"

    def run_for_channel(self, cfg: dict, channel_id: str, provider: str = "manual", answer: Path | None = None, count: int = 5) -> AgentResult:
        channel = channel_by_id(cfg, channel_id)
        stem = f"{channel_id}-{date.today().isoformat()}"
        if answer:
            raw = Path(answer).read_text(encoding="utf-8")
        else:
            prompt = render_prompt(PROMPT, channel=channel["name"], topic=channel["topic"], language=channel["language"], count=count)
            raw = complete(prompt, provider, OUT_DIR / f"{stem}.prompt.md")
        ideas = validate_ideas(parse_json(raw))
        out = OUT_DIR / f"{stem}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"channel": channel_id, "ideas": ideas}, ensure_ascii=False, indent=2), encoding="utf-8")
        return AgentResult(True, {"ideas_file": str(out), "count": len(ideas)})
