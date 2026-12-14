# Research — AI Agents vs ChatGPT: २०२६ चं AI स्वतः काम कसं करतं? (`archive-ai-agents-2026`)

Checked: 2026-12-10

## 1. Facts table (Host-Verified Primary Source)

| Claim (scene) | Exact fact / number / date | Source URL (https) | Confidence |
|---|---|---|---|
| Architectural distinction between Workflows and Agents (2, 5, 7) | **Workflows** orchestrate LLMs and tools through predefined code paths; **Agents** are systems where LLMs dynamically direct their own processes and tool usage in an environment feedback loop (Anthropic, *Building Effective Agents*, Dec 19, 2024) | https://www.anthropic.com/research/building-effective-agents | High (Primary) |
| Latency and compute cost tradeoff (8) | Autonomous agents trade higher **latency and compute cost** for better performance on open-ended tasks; simpler workflows are often better for predictable tasks | https://www.anthropic.com/research/building-effective-agents | High (Primary) |
| Tool use & self-correction loop (4, 5, 6) | Agents plan actions, invoke tools (web, code, files, APIs), inspect ground-truth feedback from the environment, and loop until the goal is complete | https://www.anthropic.com/research/building-effective-agents · https://en.wikipedia.org/wiki/Intelligent_agent | High |

## 2. Pitfalls & wording guard
- Do **not** claim AI agents are 100% error-free or replace all jobs overnight; explicitly state the latency/cost tradeoff and that agents check/fix errors in a loop.
