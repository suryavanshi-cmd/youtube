# शून्य ते AI — भाग १०: AI Agent काम कसं करतो? (६० सेकंदात) #Shorts

## Facts used
- Agents are LLMs using tools based on environmental feedback in a loop; they need guardrails/stopping conditions and human checkpoints — Anthropic, Building effective agents (Dec 2024).
- Tool/function calling: the model returns a structured (JSON) tool call with arguments; the application executes it and sends the result back to the model — OpenAI function calling guide.
- ReAct (Yao et al., 2022, arXiv 2210.03629) interleaves reasoning traces and actions; with a simple Wikipedia API it reduced hallucination and error propagation vs chain-of-thought on HotpotQA and Fever.
- Example in scene 7 (Pune umbrella, 80% rain) is a hypothetical illustration, not a real forecast.

## Sources
- https://www.anthropic.com/research/building-effective-agents
- https://arxiv.org/abs/2210.03629
- https://developers.openai.com/api/docs/guides/function-calling
