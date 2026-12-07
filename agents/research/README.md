# Research agent

**Job:** turn a channel's topic into a short list of original, cited video ideas.

| | |
|---|---|
| Input | channel id from `config/channels.json` |
| Output | `briefs/ideas/<channel>-<date>.json` |
| Provider | `manual` (writes `*.prompt.md` for you or Claude Code to answer) or `ollama` (local) |
| Gate | factual ideas need HTTPS sources; 1–10 ideas |

```bash
python -m agents research --channel marathi_sense                # writes a prompt
python -m agents research --channel marathi_sense --answer ideas.json
python -m agents research --channel marathi_sense --provider ollama
```

The prompt lives in [`prompt.md`](prompt.md). Edit it to change tone or rules.
