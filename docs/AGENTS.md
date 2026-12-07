# Agents

| # | Agent | Folder | Input → Output | Gate | Command |
|---|---|---|---|---|---|
| 1 | Research | `agents/research` | channel topic → `briefs/ideas/*.json` | factual ideas need HTTPS sources | `python -m agents research --channel <id>` |
| 2 | Scriptwriter | `agents/scriptwriter` | idea → `briefs/drafts/*.json` | never sets rights/disclosure flags | `python -m agents write --ideas <file> --index 0` |
| 3 | Compliance | `agents/compliance` | brief → `compliant` | **mandatory**: rights, audience, AI disclosure, cited sources, asset licences, no copyright evasion | `python -m agents validate --brief <file>` |
| 4 | Narrator | `agents/narrator` | scenes → audio per scene | voice explicit; scene ≤ 20 s; video ≤ 90 s | part of `run` (`--tts`, `--voice`) |
| 5 | Renderer | `agents/renderer` | scenes + audio → `final.mp4` | — | part of `run` (`--font`) |
| 6 | QC | `agents/qc` | MP4 → checks + 3 stills | **automated**: 13 checks | `python -m agents qc --file <mp4>` |
| 7 | Reviewer | `agents/reviewer` | QC-passed job → approved / rejected | **human** | `python -m agents review --job <id> --approve --by <name>` |
| 8 | Scheduler | `agents/scheduler` | approved job → slots | daily caps, atomic, idempotent | `python -m agents schedule --job <id>` |
| 9 | Publisher | `agents/publisher` | scheduled job → platform ids | publishing switch, channel switch, approval, `--approve-publish` for public | `python -m agents publish --job <id>` |
| 10 | Analytics | `agents/analytics` | Studio CSV → report + suggestions | — | `python -m agents analytics import/report` |
| — | Orchestrator | `agents/orchestrator` | brief → … → `qc_passed` | stops at review; resumable | `python -m agents run --brief <file>` |

Every agent folder has a README with details. LLM-driven agents (research,
scriptwriter, analytics) keep their prompt in `prompt.md`, so you can tune tone and
rules without touching code. Providers: `manual` (writes the prompt for you or Claude
Code to answer, then `--answer file.json`) or `ollama` (local, `OLLAMA_MODEL`).

## Claude Code sub-agents

`.claude/agents/` holds Claude Code sub-agents that drive these stages from a chat:
`research-analyst`, `script-writer`, `compliance-reviewer`, `production-qc`,
`publisher-ops` and `analytics-analyst`. Each one knows its commands and its limits
(for example, `publisher-ops` never publishes without your explicit go-ahead).

## Adding an agent

1. `agents/<name>/agent.py` with a class extending `agents.core.base.Agent`
   (`requires`, `produces`, `fails_to`, `run(job, ctx)`; raise `GateError` to block).
2. Add its states to `agents/core/state.py` (`STATES`, `ALLOWED`).
3. Wire it into `agents/orchestrator/agent.py` and the CLI in `agents/__main__.py`.
4. README in the folder, a test in `tests/`, and a row in this table.
