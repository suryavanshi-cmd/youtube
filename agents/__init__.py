"""Content studio agents.

Each sub-package is one agent with a single job, its own README (and prompt.md
for LLM-driven agents). The orchestrator moves a job through them:

    research -> scriptwriter -> compliance -> narrator -> renderer -> qc
             -> reviewer (human) -> scheduler -> publisher -> analytics

Nothing here publishes unless config/channels.json enables publishing, the
channel is enabled, and a human approved the job.
"""

PIPELINE = [
    "research",
    "scriptwriter",
    "compliance",
    "narrator",
    "renderer",
    "qc",
    "reviewer",
    "scheduler",
    "publisher",
    "analytics",
]
