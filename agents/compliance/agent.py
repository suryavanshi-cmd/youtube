"""Compliance agent: the mandatory rights, disclosure and sourcing gate.

A job that fails here is BLOCKED and never reaches rendering or publishing.
"""
from __future__ import annotations

from pathlib import Path

from ..core.base import Agent, AgentResult, Context, GateError
from ..core.brief import validate_brief
from ..core.config import ROOT

# Phrases that signal copyright-evasion or misleading edits. Found anywhere in the brief = blocked.
BLOCKED_PHRASES = (
    "avoid copyright", "bypass content id", "content id bypass", "reupload", "re-upload",
    "pitch shift to avoid", "mirror to avoid", "no copyright infringement intended",
)


def check_brief(brief: dict, cfg: dict) -> list[str]:
    """Return every problem found (empty list = pass)."""
    problems: list[str] = []
    try:
        validate_brief(brief, cfg)
    except ValueError as exc:
        return [str(exc)]
    if brief.get("rights_confirmed") is not True:
        problems.append("rights_confirmed must be true: confirm you own or licensed every asset, voice and music")
    if not isinstance(brief.get("made_for_kids"), bool):
        problems.append("made_for_kids must be set explicitly (true/false)")
    if brief.get("synthetic_media_reviewed") is not True:
        problems.append("synthetic_media_reviewed must be true: check the platform's altered/synthetic content disclosure")
    if brief["kind"] == "factual" and not brief.get("sources"):
        problems.append("factual briefs require HTTPS sources")
    if brief["kind"] == "factual":
        missing = [s for s in brief.get("sources", []) if s not in brief["description"]]
        if missing:
            problems.append("cite every source URL in the description: " + ", ".join(missing))
    text = " ".join([brief["title"], brief["description"], *(s["text"] + " " + s["narration"] for s in brief["scenes"])]).lower()
    for phrase in BLOCKED_PHRASES:
        if phrase in text:
            problems.append(f"blocked phrase '{phrase}': no copyright-evasion content")
    for asset in brief.get("assets", []):
        path = (ROOT / asset["path"]) if not Path(asset["path"]).is_absolute() else Path(asset["path"])
        if not path.is_file():
            problems.append(f"asset not found: {asset['path']}")
        if asset["license"] in {"licensed", "cc_by"} and not asset.get("proof"):
            problems.append(f"asset {asset['path']} needs a 'proof' (license URL, invoice or file)")
    return problems


class ComplianceAgent(Agent):
    name = "compliance"
    requires = "brief_ready"
    produces = "compliant"
    fails_to = "blocked_compliance"

    def run(self, job: dict, ctx: Context) -> AgentResult:
        problems = check_brief(job["brief"], ctx.cfg)
        if problems:
            raise GateError("; ".join(problems))
        return AgentResult(True, {}, ["rights, audience, disclosure and sourcing gates passed"])
