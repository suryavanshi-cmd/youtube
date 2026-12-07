"""Reviewer agent: records a person's approve/reject decision. It never decides on its own."""
from __future__ import annotations

from ..core.base import Agent, AgentResult, Context, GateError

CHECKLIST = [
    "Watched the whole video with sound",
    "Every fact matches a cited source",
    "Text is spelled and shaped correctly (Devanagari too)",
    "Rights cover every visual, voice, font and music",
    "Synthetic/altered content disclosure decided",
    "Title and description are honest; audience setting correct",
]


class ReviewerAgent(Agent):
    name = "reviewer"
    requires = "qc_passed"

    def decide(self, job: dict, ctx: Context, approve: bool, by: str, note: str = "") -> dict:
        if job["state"] != "qc_passed":
            raise GateError(f"Only QC-passed jobs can be reviewed (job is {job['state']})")
        if not by.strip():
            raise GateError("Say who reviewed it (--by)")
        if approve:
            return ctx.store.transition(job["id"], "approved", self.name, f"approved by {by}: {note}".strip(": "),
                                        {"review": {"by": by, "note": note, "decision": "approved"}})
        if not note.strip():
            raise GateError("Give a reason when rejecting (--note)")
        return ctx.store.transition(job["id"], "rejected", self.name, f"rejected by {by}: {note}",
                                    {"review": {"by": by, "note": note, "decision": "rejected"}})
