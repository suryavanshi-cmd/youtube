"""Optional LLM providers for the research and scriptwriter agents.

`manual` (default) writes the prompt to a file and stops, so a person or
Claude Code can answer it. `ollama` calls a local Ollama server. No cloud key
is needed for either.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

from .base import NeedsHuman

PROVIDERS = ("manual", "ollama")


def render_prompt(template_path: Path, **values) -> str:
    text = Path(template_path).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def complete(prompt: str, provider: str, prompt_out: Path, model: str | None = None) -> str:
    if provider == "manual":
        prompt_out.parent.mkdir(parents=True, exist_ok=True)
        prompt_out.write_text(prompt, encoding="utf-8")
        raise NeedsHuman(f"Prompt written to {prompt_out}; save the JSON answer and pass it back with --answer", prompt_out)
    if provider == "ollama":
        host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        body = json.dumps({"model": model or os.getenv("OLLAMA_MODEL", "qwen2.5:7b"), "prompt": prompt, "stream": False, "format": "json"}).encode()
        req = urllib.request.Request(host.rstrip("/") + "/api/generate", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read())["response"]
    raise ValueError(f"Unknown provider {provider}; choose from {PROVIDERS}")


def parse_json(text: str):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text[text.find("\n") + 1:]
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=0)
    return json.loads(text[start:])
