# Scriptwriter agent

**Job:** turn one research idea into a production brief (`briefs/drafts/*.json`).

| | |
|---|---|
| Input | an ideas file from the research agent + idea index |
| Output | a brief that passes `validate`, with `rights_confirmed` and `synthetic_media_reviewed` set to **false** |
| Provider | `manual` or `ollama` (see `agents/core/llm.py`) |

The writer never confirms rights or disclosure. A person reads the draft, checks
every fact against its source, and flips those flags before the compliance agent
will accept it.

```bash
python -m agents write --ideas briefs/ideas/marathi_sense-2026-12-07.json --index 0
python -m agents write --ideas ... --index 0 --answer draft.json
```
