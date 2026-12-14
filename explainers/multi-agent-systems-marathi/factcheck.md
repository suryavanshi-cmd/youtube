# Fact-check: multi-agent-systems-marathi

Checked 2026-12-10 against the brief's sources plus independent ones (arXiv HTML v3 author affiliations, NeurIPS 2025 poster page, Google Developers Blog, Anthropic news).

## Primary-source facts used

| Fact | Source text | URL |
|---|---|---|
| Agents use about 4x the tokens of chat. Multi-agent systems use about 15x. | "agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats" | https://www.anthropic.com/engineering/multi-agent-research-system (13 Jun 2025) |
| +90.2% | Multi-agent (Opus 4 lead + Sonnet 4 subagents) "outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval" | same |
| Time cut by up to 90% | parallelization "cut research time by up to 90% for complex queries" | same |
| Token usage and variance | On BrowseComp, "token usage by itself explains 80% of the variance". With tool calls and model choice, the three factors explain 95%. | same |
| Start with the simplest solution | "finding the simplest solution possible, and only increasing complexity when needed". Lists prompt chaining with gates, parallelization, orchestrator-workers and evaluator-optimizer. | https://www.anthropic.com/engineering/building-effective-agents (19 Dec 2024) |
| MCP launch | 25 Nov 2024. Connects AI assistants to data, content repositories and tools. | https://www.anthropic.com/news/model-context-protocol |
| A2A launch | 9 Apr 2025 (Google). Agent-to-agent; "complements Anthropic's MCP". | https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/ |
| MAST | 14 failure modes in 3 categories, "1600+ annotated traces", 7 frameworks (v3, Oct 2025). All authors are at UC Berkeley. | https://arxiv.org/abs/2503.13657 · https://arxiv.org/html/2503.13657v3 · https://neurips.cc/virtual/2025/poster/121528 |
| ReAct | Reasoning traces (thought), action, observation, repeated in a loop | https://arxiv.org/abs/2210.03629 |

## Claims

| # | Scene / field | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | title, Hook (`voiceover`, `ost`, `params.lines`, `circle`) | "एक काम. अनेक एजंट. टोकन १५ पट!" | ⚠️ imprecise | https://www.anthropic.com/engineering/multi-agent-research-system | The source says "about 15×", measured against chat and in Anthropic's own data. The hook drops both "about" and the baseline. Only the on-screen `note` attributes it, and scene 2 gives the baseline about 3 s later. Suggested voiceover: `एक काम. अनेक एजंट. चॅटपेक्षा सुमारे १५ पट टोकन!` with spoken `एक काम. अनेक एजंट. चॅटपेक्षा सुमारे — पंधरा पट टोकन!`. If the 3 s hook can't fit that, keep the line and change the title to `…आणि टोकन सुमारे १५ पट!` |
| 2 | Token bars | Anthropic says multi-agent uses about 15x the tokens of a simple chat (bars 1 vs 15) | ✅ | same | n/a |
| 3 | LLM alone | An LLM on its own is text in, text out. It can't run search or code by itself. | ✅ | https://www.anthropic.com/engineering/building-effective-agents | n/a |
| 4 | Tools | The LLM writes the tool call, the program runs the tool and the result goes back to the LLM | ✅ | https://openai.github.io/openai-agents-python/ | n/a |
| 5 | Agent loop | Thought, action, observation, repeated until done, is an agent (labelled as a simplification) | ✅ | https://arxiv.org/abs/2210.03629 · building-effective-agents ("LLMs using tools based on environmental feedback in a loop") | n/a |
| 6 | Context window | History builds up in the context window, which is limited and can fill on long tasks | ✅ | multi-agent-research-system (contexts over 200,000 tokens get truncated) | n/a |
| 7 | Many agents | Each agent has its own instructions, tools and context window | ✅ | multi-agent-research-system ("subagents … each with their own context windows") | n/a |
| 8 | Orchestrator | The lead agent splits the work, hands it to workers and combines the results | ✅ | building-effective-agents (orchestrator-workers) | n/a |
| 9 | Pipeline | Output feeds the next input, with checks in between, and it is slower because it runs in sequence | ✅ | building-effective-agents (prompt chaining with gates trades latency for accuracy) | n/a |
| 10 | Parallel | Same input to several agents at once, then merge | ✅ | building-effective-agents (parallelization) | n/a |
| 11 | Critic loop | Writer plus critic, looping until pass or a round limit | ✅ | building-effective-agents (evaluator-optimizer) | n/a |
| 12 | How they talk | Agents talk in "four ways": message, shared state, handoff, tool call | ✅ (editorial grouping) | https://openai.github.io/openai-agents-python/ (handoffs, agents-as-tools) | This is a teaching grouping, not a sourced taxonomy. Optional: `एजंट मुख्यतः चार प्रकारे बोलतात: …` |
| 13 | MCP vs A2A | MCP links an agent to tools and data (Anthropic, Nov 2024). A2A links agent to agent (Google, Apr 2025). Both are open protocols. | ✅ | anthropic.com/news/model-context-protocol (25 Nov 2024) · developers.googleblog.com A2A post (9 Apr 2025) · https://a2a-protocol.org/latest/ | n/a. Note: A2A is now run by the Linux Foundation, but "Google, April 2025" is correct as its origin. |
| 14 | Gain | Agents run at the same time, each with its own instructions and a fresh, small context | ✅ | multi-agent-research-system | n/a |
| 15 | Anthropic result | Multi-agent beat a single agent by 90.2% on Anthropic's own research test (June 2025) | ✅ | multi-agent-research-system | n/a. It is correctly labelled as Anthropic's internal test. The baseline was single-agent Claude Opus 4, if more precision is ever wanted. |
| 16 | Anthropic result | Time cut by up to 90% on complex questions | ✅ | same | n/a |
| 17 | Token cost bars | Chat 1x, single agent about 4x, multi-agent about 15x | ✅ | same | n/a |
| 18 | Token cost | "Anthropic च्या विश्लेषणात, कामगिरीतला बहुतेक फरक टोकन वापरामुळेच." | ⚠️ imprecise | same ("token usage by itself explains 80% of the variance" on BrowseComp) | The source is a statistical finding on one benchmark: 80% of the variance across runs. It does not say the multi-agent vs single-agent gap is "caused only by" tokens, which is what "मुळेच" claims. voiceover: `चॅट एक पट, एजंट सुमारे ४ पट, मल्टी-एजंट सुमारे १५ पट टोकन. Anthropic च्या एका चाचणीत, कामगिरीतल्या फरकापैकी सुमारे ८०% फरक टोकन वापराशी जोडलेला.` spoken_voiceover: `चॅट एक पट, एजंट सुमारे चार पट, मल्टी-एजंट सुमारे — पंधरा पट टोकन. अँथ्रॉपिकच्या एका चाचणीत, कामगिरीतल्या फरकापैकी सुमारे ऐंशी टक्के फरक टोकन वापराशी जोडलेला.` Move the cue word from `वापरामुळेच` to `वापराशी`. |
| 19 | Failures | Berkeley study: 14 kinds of failure in 1,600+ traces | ✅ | arxiv.org/abs/2503.13657 (v3) · arxiv.org/html/2503.13657v3 (all authors at UC Berkeley) | n/a. 1,600+ comes from v3 (Oct 2025). v1 had about 150 traces, so cite the latest version. |
| 20 | Failures `params.items` | Step repetition, missed stop point, task spec broken, verification fails | ✅ | FM-1.3, FM-1.5, FM-1.1, FM-3.3 in arxiv.org/html/2503.13657v3 | n/a |
| 21 | Verdict loop | Anthropic's advice: simple solution first. Use multiple agents only if the work splits into independent pieces. | ✅ | building-effective-agents ("simplest solution possible") · multi-agent-research-system (poor fit when agents must share context or have many dependencies) | n/a. "तरच" is a fair paraphrase. |
| 22 | description | Figures are from 2025 sources. +90.2% and ~15x are Anthropic's own measurements. 14 failure types and 1,600+ traces come from UC Berkeley's MAST. | ✅ | as above | Optional: the phrase "माहिती डिसेंबर 2026 पर्यंतची" is ambiguous. Use `(डिसेंबर 2026 मध्ये तपासलेले)`. |

## spoken_voiceover vs voiceover numbers

All match: १५ = पंधरा (Hook, Token bars, Token cost), ९०.२% = नव्वद पूर्णांक दोन टक्के, ९०% = नव्वद टक्क्यांपर्यंत, ४ = चार, १,६०० = सोळाशे, चौदा = चौदा. MCP is read as एमसीपी and A2A as ए-टू-ए. No mismatches.

## Marathi terms

The technical terms (टूल कॉल, कॉन्टेक्स्ट विंडो, ऑर्केस्ट्रेटर, हँडऑफ, शेअर्ड स्टेट, मर्ज) are standard transliterations, used correctly. "सरस" for "outperformed" is fine. No translation errors found.

## Verdict

0 ❌, 2 ⚠️ (#1 hook drops "about" and the baseline; #18 "मुळेच" overstates the 80%-variance finding).

PASS (no ❌, 2 ⚠️). Applying fix #18 is strongly recommended before the final render.
