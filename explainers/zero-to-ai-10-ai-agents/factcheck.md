# Fact-check: zero-to-ai-10-ai-agents

Checked: 2026-12-10. Scope: `title`, `description`, every scene's `voiceover`, `ost` and visual `params`.
The brief has no `spoken_voiceover` field, so there was nothing to compare against `voiceover`. The spoken "दोन हजार बावीस" matches the on-screen "२०२२" and "2022".

Sources fetched:
- Brief source A: https://www.anthropic.com/research/building-effective-agents
- Brief source B: https://arxiv.org/abs/2210.03629 (ReAct, Yao et al., v1 submitted 6 Oct 2022, ICLR 2023)
- Brief source C: https://platform.openai.com/docs/guides/function-calling (now 301-redirects to https://developers.openai.com/api/docs/guides/function-calling)
- Independent: Google Research blog on ReAct, https://research.google/blog/react-synergizing-reasoning-and-acting-in-language-models/ ; ReAct full paper PDF, https://arxiv.org/pdf/2210.03629 (Sec. 3.3 failure analysis: hallucination is 56% of CoT failures; false positives 14% CoT vs 6% ReAct)

## Claims

| # | Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Hook (VO) | "चॅटबॉट फक्त बोलतो. एजंट काम करतो — शोधतो, कोड चालवतो, ईमेल लिहितो." | ⚠️ imprecise | In 2026, mainstream chatbot apps (ChatGPT, Claude, Gemini) already search the web and run code, so they are agents. Source A separates agents from plain LLM calls and workflows, not from "chatbots". | `साधा चॅटबॉट फक्त बोलतो. एजंट काम करतो — शोधतो, कोड चालवतो, ईमेल लिहितो. पण कसं?` |
| 2 | Diff (VO + params) | "चॅटबॉट एकदा उत्तर देतो… एजंट एका ध्येयासाठी स्वतः पावलं ठरवतो, आणि टूल्स वापरतो"; left card "एकच पाऊल", "फक्त मजकूर" | ⚠️ (same issue as #1) | Source A defines agents as "systems where LLMs dynamically direct their own processes and tool usage". The agent half is correct. The chatbot half is only true of a plain chatbot. | VO: `फरक सोपा: साधा चॅटबॉट एकदा उत्तर देतो. एजंट एका ध्येयासाठी स्वतः पावलं ठरवतो, आणि टूल्स वापरतो.` Left card `title`: `"Plain Chatbot"` (Latin is fine here) |
| 3 | Tools | Tools include web search, calculator, database, code, calendar, API | ✅ | Source A (tools/augmented LLM), Source C (function calling to external systems) | none |
| 4 | ToolCall (VO) | "एलएलएम फक्त मजकूर लिहू शकतो… तो एक खास मेसेज लिहितो: हे टूल, हे इनपुट" | ✅ | Source C: the model returns a function call with a `name` and JSON `arguments`. The model does not run anything itself. | none |
| 5 | ToolCall (params) | JSON `{"tool": "get_weather", "input": {"city": "Pune"}}` | ✅ (illustrative) | Real APIs use `name` + `input` (Anthropic) or `name` + `arguments` (OpenAI). `get_weather` is OpenAI's own sample function (Source C). The video presents this JSON as a sketch. | Optional, for accuracy: change `"tool"` to `"name"` |
| 6 | Run | "तुमचा प्रोग्राम ते टूल खरंच चालवतो, आणि निकाल परत मॉडेलला देतो. मॉडेल तो वाचून पुढचं ठरवतो." | ✅ | Source C, steps 3–5: the app executes the call, sends the result back, and the model replies or calls more tools | none |
| 7 | Loop | Think → Act → Observe, repeated until the task is done | ✅ | Source B (Thought / Action / Observation traces); Source A: "LLMs using tools based on environmental feedback in a loop" | none |
| 8 | Example | get_weather(Pune), "पाऊस 80%", "छत्री घ्या" | ✅ (hypothetical) | Made-up worked example, not a forecast, and the "उदाहरण" headline frames it as one | none |
| 9 | ReAct (ost/VO/params) | Name "ReAct" = Reasoning + Acting; Yao et al., 2022 | ✅ | Source B: title "ReAct: Synergizing Reasoning and Acting…", arXiv v1 6 Oct 2022; independent Google Research blog, Nov 2022 | none |
| 10 | ReAct (VO) | "दोन हजार बावीसच्या पेपरमध्ये विकिपीडिया टूलमुळे खोटी उत्तरं कमी झाली." | ⚠️ imprecise | Source B abstract: ReAct "overcomes issues of hallucination… prevalent in chain-of-thought reasoning" through "a simple Wikipedia API". The comparison is with CoT (reasoning alone), not with all answers. In the paper's 200-trajectory sample, false positives fell from 14% to 6%. ReAct alone did not beat CoT on HotpotQA accuracy and made more reasoning errors (47% vs 16% of failures). As written, the line suggests a general drop in wrong answers. | `या कल्पनेचं नाव — रिॲक्ट, म्हणजे रिझनिंग अधिक ॲक्टिंग. दोन हजार बावीसच्या पेपरमध्ये, विकिपीडिया शोधू दिल्यावर, फक्त विचार करणाऱ्या पद्धतीपेक्षा मॉडेलने कमी गोष्टी मनाने रचल्या.` |
| 11 | Guardrails | Risks are a wrong tool, an endless loop, or acting without permission; the fix is limits (max_steps) plus human approval | ✅ | Source A: "stopping conditions (such as a maximum number of iterations)", "pause for human feedback at checkpoints", "appropriate guardrails", "compounding errors" | none |
| 12 | Recap | LLM = brain, tools = hands, loop = persistence | ✅ (analogy) | Matches Source A's "augmented LLM + loop" framing | none |
| 13 | Outro | Quantization makes a big model "smaller" | ✅ | Quantization lowers numeric precision, so memory and file size shrink while the parameter count stays the same. "लहान" is fine as a teaser. | none |
| 14 | Title | "(६० सेकंदात)" | ✅ | 11 scenes × 4 s = 44 s, which is under 60 s and within `max_seconds` 65 | none |
| 15 | Description | "Tool calling: LLM एक JSON मेसेज लिहितो, तुमचा प्रोग्राम tool चालवतो, निकाल परत… (ReAct, 2022) आणि guardrails" | ✅ | Sources B, C | Optional: update the OpenAI URL to the redirect target `https://developers.openai.com/api/docs/guides/function-calling` |

## Non-factual notes (not counted)
- The ReAct and Example voiceovers are long for 4-second scenes (roughly 18–20 words, against the 8–16 word rule in `.claude/rules/explainer-briefs.md`). The suggested ReAct fix is about the same length. To shorten it, drop "म्हणजे रिझनिंग अधिक ॲक्टिंग", because the quote card already shows it.
- `ost` digits are Devanagari (२०२२). This is correct for the Kalam font.
- Source C's URL now returns a 301 redirect. It still resolves.

## Verdict
0 ❌, 2 ⚠️ (#1/#2 are one issue: the "plain chatbot" framing; #10 is the ReAct comparison with CoT). Both are worth fixing before the final render.

PASS
