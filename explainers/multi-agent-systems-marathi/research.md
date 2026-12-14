# Research: मल्टी-एजंट एआय सिस्टम कसे चालतात (multi-agent-systems-marathi)

Channel: marathi_sense. Format: 9:16, up to 180 s, 14-17 scenes, archive style (1-2 short sentences/scene).
Facts checked: 2026-12-10. Most primary sources are from 2024-2025; the field moves fast, so the description must say "(माहिती डिसेंबर 2026 पर्यंतची; आकडे 2025 च्या स्रोतांचे)".
Owner rule: NO real-world analogies (no kitchen/office/team). Everything is explained with the system's own parts: boxes, arrows, loops, bars.

## 1. Core story (16 beats, one beat = one scene)

Each beat = diagram to show.

1. **Hook.** One chat answer = 1 unit of tokens; a multi-agent run = about 15 units. Why pay more? Show: bar chart 1 vs 15.
2. **LLM alone.** An LLM takes text in and gives text out. It cannot search or run code by itself. Show: a single box "LLM", arrow in, arrow out.
3. **Tools.** Add tools (search, code run, file read) and the LLM can ask for a tool call; the program runs it and returns the result. Show: LLM box with tool boxes attached by arrows.
4. **Agent = loop.** An agent is an LLM using tools in a loop on feedback from the environment: think -> act -> observe -> repeat until done. Show: circular loop diagram, 3 nodes, with a "done?" exit.
5. **Memory + context window.** The loop's history lives in the context window (limited size); extra notes go to external memory. Show: a filling bar "context window" and a separate "memory" box.
6. **Multi-agent defined.** Several agents (each = own LLM call + own instructions + own tools + own context) pass messages. Show: 3 agent boxes, each with its own small context bar, connected by arrows.
7. **Pattern 1: orchestrator-worker.** A lead agent splits the task at runtime, sends subtasks to workers, and merges the results. Show: tree diagram, lead on top, 3 workers, arrows down (tasks) and up (results).
8. **Pattern 2: sequential pipeline.** Output of agent A becomes input of agent B, then C; fixed steps. Show: left-to-right chain with a "check" gate between steps.
9. **Pattern 3: parallel fan-out + merge.** The same input goes to N agents at once, then a merge step (split work, or vote). Show: one arrow splitting into 3 parallel lanes, then joining; a timeline showing 3 lanes finish at once vs one after another.
10. **Pattern 4: critic loop (generator + evaluator).** One agent writes, another reviews and sends feedback, repeat until accepted or limit reached. Show: two boxes in a loop with a "pass / fail" diamond and a "max N rounds" counter.
11. **How agents talk.** (a) messages, (b) shared state/blackboard that everyone reads and writes, (c) handoff = control passes to another agent, (d) tool call. Show: 4 mini-diagrams in a 2x2 grid.
12. **Protocols.** MCP connects an agent to tools and data; A2A connects an agent to other agents. Show: two-layer diagram: agent <-MCP-> tools; agent <-A2A-> agent.
13. **Why use several.** Parallelism (speed), specialisation (own instructions/tools), separate context windows (each worker gets a fresh, smaller context). Anthropic's reported result: +90.2% on its internal research eval, up to 90% less time on complex queries. Show: 3 icons-as-labels + the +90.2% number as a counter_stat; timeline compare.
14. **The cost.** Chat 1x, agent ~4x, multi-agent ~15x tokens (Anthropic). Anthropic found token usage alone explained 80% of performance variance on BrowseComp, so part of the gain is simply "more compute spent". Show: bar chart 1 / 4 / 15 and a pie/fraction "80%".
15. **How they fail.** Berkeley study: 14 failure modes found across 1,600+ annotated traces from 7 frameworks. Examples: step repetition (loops), unaware of when to stop, disobeying the task spec, wrong or missing verification, errors compounding. Show: checklist of 3-4 failure labels with a looping arrow; a chart of 3 failure categories (41.77 / 36.94 / 21.30 %).
16. **When ONE agent is better + recap/outro.** Anthropic: use the simplest solution; agentic systems trade latency and cost for performance. Tasks needing the same shared context or many inter-agent dependencies fit multi-agent poorly. Show: decision flowchart "task splits into independent parts? yes -> multi / no -> single agent (or a fixed workflow)". Callback to hook: 15x is worth it only if the task value is high.

(If 17 scenes are allowed, split beat 11 into "messages + shared state" and "handoff + tool call".)

## 2. Facts table

| # | Claim | Exact number / date | Source | Confidence |
|---|---|---|---|---|
| 1 | Anthropic's multi-agent Research system: lead agent coordinates, delegates to specialised subagents running in parallel | Lead = Claude Opus 4, subagents = Claude Sonnet 4. Post dated 13 Jun 2025 | https://www.anthropic.com/engineering/multi-agent-research-system | high |
| 2 | Multi-agent beat single agent on Anthropic's internal research eval (vendor claim, internal eval, not independent) | "outperformed single-agent Claude Opus 4 by 90.2%" | https://www.anthropic.com/engineering/multi-agent-research-system | high (as vendor claim) |
| 3 | Token usage: agents vs chat | agents ~4x more tokens than chat; multi-agent ~15x more than chat | https://www.anthropic.com/engineering/multi-agent-research-system | high (vendor figure; "about") |
| 4 | Token usage explains most of performance variance (BrowseComp) | 3 factors explain 95% of variance; token usage alone 80%; others = number of tool calls and model choice | https://www.anthropic.com/engineering/multi-agent-research-system | high |
| 5 | Parallelism cut research time | lead spins up 3-5 subagents in parallel; subagents use 3+ tools in parallel; time cut "by up to 90% for complex queries" | https://www.anthropic.com/engineering/multi-agent-research-system | high |
| 6 | Effort scaling rule | simple fact-finding = 1 agent with 3-10 tool calls; complex research = 10+ subagents | same | high |
| 7 | Early failure: over-spawning | early agents spawned "50 subagents for simple queries" | same | high |
| 8 | Separate context windows are a reason for multi-agent; lead saves its plan to memory because context can be truncated | quote: subagents "facilitate compression by operating in parallel with their own context windows" | same | high |
| 9 | Subagents write results to external storage and pass light references back to avoid information loss ("game of telephone" problem) | qualitative | same | high |
| 10 | Poor fit for multi-agent today: tasks where all agents need the same context, or with many inter-agent dependencies; coding has fewer parallelisable parts; task value must justify cost | qualitative | same | high |
| 11 | Workflow vs agent definition | Workflows = LLMs and tools orchestrated through predefined code paths; agents = LLMs dynamically direct their own process and tool use | https://www.anthropic.com/engineering/building-effective-agents | high |
| 12 | Agent = "typically just LLMs using tools based on environmental feedback in a loop" | quote | same | high |
| 13 | Five patterns: prompt chaining, routing, parallelization (sectioning / voting), orchestrator-workers, evaluator-optimizer | names as listed | same | high |
| 14 | Advice: use the simplest solution; agentic systems trade latency and cost for better task performance; autonomy means higher costs and potential compounding errors | quotes | same | high |
| 15 | ReAct: reasoning and acting interleaved (think-act-observe idea) | first submitted 6 Oct 2022; ICLR version v3 10 Mar 2023; +34% (ALFWorld) and +10% (WebShop) absolute success vs imitation/RL | https://arxiv.org/abs/2210.03629 | high |
| 16 | OpenAI Agents SDK: agents = LLMs with instructions and tools; "agents as tools / handoffs" to delegate; guardrails; sessions (memory); tracing; built-in loop that continues until the task is complete | docs page text | https://openai.github.io/openai-agents-python/ | high |
| 17 | MCP announced by Anthropic | 25 Nov 2024; open standard for connecting AI apps to data sources/tools | https://www.anthropic.com/news/model-context-protocol | high |
| 18 | MCP spec: hosts / clients / servers over JSON-RPC 2.0; servers offer resources, prompts, tools | spec version 2025-06-18 (newer versions may exist; not checked) | https://modelcontextprotocol.io/specification/2025-06-18 | high |
| 19 | A2A announced by Google | 9 Apr 2025; 50+ technology partners at launch; builds on HTTP, SSE, JSON-RPC; Agent Card (JSON capability advert), Task with lifecycle, artifact as output; client agent vs remote agent; "complements" MCP | https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/ | high |
| 20 | A2A today: open protocol for opaque agentic apps; "MCP connects an agent to tools, APIs, and data. A2A connects it to other agents."; Linux Foundation neutral governance; Apache 2.0; docs say spec v1.0 (as of 10 Dec 2026) | https://a2a-protocol.org/latest/ | med-high (governance/version wording from the live docs page) |
| 21 | MAST study: 14 failure modes, 3 categories; 1,600+ annotated traces; 7 multi-agent frameworks; 150 traces used to build taxonomy; annotator agreement kappa 0.88; abstract: performance gains of multi-agent systems on popular benchmarks are "often minimal" | paper submitted 17 Mar 2025, v3 26 Oct 2025 | https://arxiv.org/abs/2503.13657 | high |
| 22 | MAST category shares of observed failures: FC1 system design 41.77%, FC2 inter-agent misalignment 36.94%, FC3 task verification 21.30% | Berkeley project page | https://sky.cs.berkeley.edu/project/mast/ | med. Note: summing the per-mode % in the arXiv HTML table gave 44.2 / 32.35 / 23.5, which disagrees. If used on screen, say "सुमारे ४०% / ३७% / २१%" or avoid the split and show only "१४ प्रकार" |
| 23 | Individual failure modes in MAST (per-mode share, arXiv HTML v3): step repetition 15.7%, reasoning-action mismatch 13.2%, unaware of termination conditions 12.4%, disobey task spec 11.8%, incorrect verification 9.1% | per-mode shares of failures in the annotated data | https://arxiv.org/html/2503.13657v3 | med (read via summarised fetch; re-check before putting on screen) |
| 24 | MAST interventions on ChatDev: clarifying the final-say role raised success +9.4%; adding a task-objective verification step +15.6% (ProgramDev) | arXiv v3 | https://arxiv.org/html/2503.13657v3 | med |
| 25 | Counter-view: Cognition (Devin) argues multi-agent is "very fragile" now; principles: share full context/traces; actions carry implicit decisions, conflicting decisions give bad results | post dated 12 Jun 2025 | https://cognition.com/blog/dont-build-multi-agents | high (as vendor opinion) |

Not independently verified: OpenAI Swarm details (not fetched; skip or only say "OpenAI Agents SDK" which is verified above). The 90.2% and 15x are Anthropic's own reports on its own system and eval; no independent replication found. Say "Anthropic च्या मते".

## 3. Hook angles (Marathi, each <= 12 words)

1. Surprising number: **"एकापेक्षा जास्त एआय एजंट म्हणजे १५ पट खर्च! का?"**
2. Contradiction: **"जास्त एजंट म्हणजे जास्त हुशार? नेहमी नाही!"**
3. Direct question: **"एआय एजंट आपापसात कसे बोलतात? आत काय चालतं?"**

## 4. Visual ideas per beat (summary; see section 1 for detail)

| Beat | Visual type | What |
|---|---|---|
| 1 | bar chart | 1x vs 15x token bars, "१५x" big counter |
| 2 | diagram | LLM box, text in / text out |
| 3 | diagram | LLM + tool boxes, arrow "tool call" and "result" |
| 4 | loop diagram | think -> act -> observe -> (done?) |
| 5 | bar + box | context window filling up; "memory" box beside it |
| 6 | diagram | 3 agent boxes, each own small context bar, message arrows |
| 7 | tree flowchart | lead -> 3 workers -> merge |
| 8 | chain flowchart | A -> B -> C with check gates |
| 9 | flowchart + timeline | fan-out/merge; parallel lanes vs serial lane lengths (no invented durations; label as "उदाहरण, मोजमाप नाही") |
| 10 | loop diagram | generator <-> critic, pass/fail diamond, round counter |
| 11 | 2x2 grid | message, shared state (blackboard), handoff, tool call |
| 12 | layered diagram | MCP (agent-tool) and A2A (agent-agent), with years 2024 / 2025 timeline |
| 13 | counter_stat | "+९०.२%" (Anthropic internal eval), "९०% वेळ कमी" |
| 14 | bar chart | 1 / 4 / 15 tokens; "८०%" fraction of variance explained by tokens |
| 15 | checklist + bar | failure labels; 3-segment bar of failure categories |
| 16 | decision flowchart | independent parts? shared context? worth the cost? -> single / multi |

## 5. Pitfalls (do NOT claim)

- Do NOT say multi-agent is always better or faster. Anthropic itself says it costs ~15x tokens, suits high-value, parallelisable tasks; the MAST paper says benchmark gains are "often minimal".
- 90.2% = Anthropic's internal research eval, one system (Opus 4 lead + Sonnet 4 subagents), June 2025. Not a general law. Do not call it "accuracy" or "90.2% better in general".
- "15x" and "4x" are Anthropic's approximate figures ("about"). Don't use them as a universal constant; say "Anthropic च्या मते सुमारे".
- "Up to 90% time" = for complex queries, upper bound.
- 80% variance by tokens is for BrowseComp analysis; phrase as "बहुतेक फरक टोकन वापरामुळे" and keep the "Anthropic" attribution. Avoid implying causation that "just spend more tokens = same gain".
- MCP is for agent-to-tools/data, A2A for agent-to-agent. Do not say MCP lets agents talk to each other as a main role. MCP spec itself has a "sampling" client feature, but keep it out of a 3-minute video.
- Do not claim A2A is the industry standard everyone uses; only that it is an open protocol with 50+ launch partners (Apr 2025), now under Linux Foundation governance per its docs. Version "v1.0" is from the live docs page; re-check before stating.
- Do not describe patterns as the only ones. Names (orchestrator-worker, evaluator-optimizer etc.) are Anthropic's labels; other frameworks use "supervisor", "handoff", "debate". Say "सामान्य पॅटर्न".
- "Debate" between agents: no verified number gathered; do not claim debate improves accuracy. Use the critic/evaluator loop from Anthropic's post only.
- The "think -> act -> observe" wording is a simplification; ReAct (2022) interleaves reasoning and actions, Anthropic says "tool use based on environmental feedback in a loop". Fine to teach, but label it "सोपी मांडणी".
- Do not say agents "understand" or "decide like humans". Say the LLM outputs the next step as text.
- Do not use real-world analogies (owner rule). Avoid words like कंपनी, टीम, मॅनेजर, स्वयंपाकघर, आचारी, ऑफिस. Words "orchestrator/worker/supervisor" are technical terms and are fine, but explain them by diagram role ("हा एजंट कामाचे तुकडे करतो").
- MAST category percentages: sources disagree slightly (Berkeley page 41.77/36.94/21.30 vs sums of table 44.2/32.35/23.5). Prefer "१४ प्रकारच्या चुका, १,६०० पेक्षा जास्त नोंदी" which is solid.
- Cognition's critique is an opinion from Jun 2025 and Anthropic's post (13 Jun 2025) disagrees on the approach; present as "दोन मते", not as settled.
- Do not state costs in rupees; no verified per-token price gathered.

## 6. Simple Marathi term suggestions

| English | Suggested on-screen / voiceover (spoken) |
|---|---|
| agent | एजंट (एआय एजंट) |
| LLM | एलएलएम / भाषा मॉडेल |
| tool / tool call | टूल / टूल कॉल |
| loop | लूप / फेरी (वारंवार चक्र) |
| think -> act -> observe | विचार -> कृती -> निरीक्षण |
| context window | कॉन्टेक्स्ट विंडो (मॉडेलला एका वेळी दिसणारा मजकूर) |
| token | टोकन |
| memory | मेमरी / साठवलेल्या नोंदी |
| orchestrator / supervisor | ऑर्केस्ट्रेटर (मुख्य एजंट) |
| worker / subagent | वर्कर (उप-एजंट) |
| pipeline | पाइपलाइन (एकामागून एक टप्पे) |
| parallel / fan-out / merge | एकाच वेळी / वाटून देणे / एकत्र करणे |
| critic / reviewer | क्रिटिक (तपासणारा एजंट) |
| shared state / blackboard | सामायिक नोंदवही (shared state) |
| handoff | हँडऑफ (नियंत्रण दुसऱ्या एजंटकडे) |
| protocol | प्रोटोकॉल (संवादाचा ठरलेला नियम) |
| MCP / A2A | एमसीपी / ए-टू-ए |
| compounding error | चुका वाढत जाणे |

## 7. Viral Curiosity & Retention Triggers (3-Trigger Test)

**Personal Stakes (next 12 months):** Every AI app a viewer uses (coding assistants, "deep research" modes, customer-support bots, phone assistants) is moving toward agent loops, and multi-agent runs use ~15x tokens by Anthropic's figure. That affects (a) usage limits and subscription tiers, (b) API bills if they build projects, (c) why an AI tool sometimes "gets stuck in a loop" or does a lot of work for a simple question, (d) career: "agent design" is a skill for students building AI projects. No verified price data was gathered, so keep the stake qualitative ("मर्यादा आणि खर्च").

**3 Thumbnail / OST triggers (<= 4 words):**
1. "१५ पट खर्च!"
2. "एजंट अडकतात!"
3. "९०% वेळ कमी"

**3 Mid-Video Re-Hooks:**
- ~25% (after the loop/agent defined, beat 4-5): "पण एक एजंट अडकला तर? त्याची मेमरी संपते..." (context window fills, the single agent hits a limit; tease that several agents solve this and create a new problem).
- ~55% (after the 4 patterns, beat 10-11): "ते जोडायचे कसे? आणि एकाच वेळी १०० एजंट सुरू झाले तर?" (tease the 50-subagents mistake and protocols MCP/A2A).
- ~80% (cost chart, beat 14): "फायदा ९०.२% पण खर्च १५ पट... आणि १४ प्रकारे सिस्टम कोसळते" (tease the failure list, then the final "when single agent is better" verdict).

**Long-form expansion (8-12 min):** "How Anthropic's research agent works, step by step" or "Why multi-agent systems fail: all 14 MAST failure modes with traces". Chapters: ReAct loop in code; context window and memory strategies; 4 patterns with diagrams; MCP and A2A message formats (Agent Card, JSON-RPC); token-cost calculator (tokens x agents); debugging with tracing; Cognition vs Anthropic debate; a decision checklist for choosing single vs multi-agent.

## 8. Source list

- https://www.anthropic.com/engineering/multi-agent-research-system
- https://www.anthropic.com/engineering/building-effective-agents
- https://openai.github.io/openai-agents-python/
- https://arxiv.org/abs/2210.03629
- https://arxiv.org/abs/2503.13657 and https://arxiv.org/html/2503.13657v3
- https://sky.cs.berkeley.edu/project/mast/
- https://www.anthropic.com/news/model-context-protocol
- https://modelcontextprotocol.io/specification/2025-06-18
- https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/
- https://a2a-protocol.org/latest/
- https://cognition.com/blog/dont-build-multi-agents
