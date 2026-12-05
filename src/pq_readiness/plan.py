"""Migration plan: an LLM turns the ranked inventory into steps. Only the inventory is sent, never file contents.

Any OpenAI-compatible endpoint works; the default is a local Ollama:
  PQ_LLM_BASE_URL (default http://localhost:11434/v1), PQ_LLM_MODEL (default qwen2.5-coder:3b), PQ_LLM_API_KEY.
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections.abc import Callable

from .libraries import Library
from .scanner import Finding

Model = Callable[[str], str]


def inventory(findings: list[Finding], libraries: list[Library]) -> list[dict[str, str]]:
    """Numbered items (F1, F2, …) in urgency order: no snippets, only metadata."""
    items = [
        {
            "id": "",
            "category": f.rule.category,
            "severity": f.rule.severity,
            "what": f"{f.rule.title} ({f.rule.algorithm})",
            "where": f"{f.path}:{f.line}",
            "fix": f.rule.fix,
        }
        for f in findings
    ]
    items += [
        {
            "id": "",
            "category": "library",
            "severity": "medium",
            "what": f"{lib.name} {lib.version}: {lib.status}",
            "where": lib.file,
            "fix": lib.note,
        }
        for lib in libraries
        if lib.needs_action
    ]
    for number, item in enumerate(items, 1):
        item["id"] = f"F{number}"
    return items


PROMPT = """You are a security engineer planning a migration to post-quantum cryptography.
Below is the cryptography inventory of a codebase as JSON, most urgent first. Write a migration plan in Markdown:
numbered steps, most urgent first, each step naming the inventory ids it covers in square brackets, e.g. [F1, F3].
Cover every high-severity item. Only refer to ids that exist. Be concrete and short.

Inventory:
{inventory}
"""


def openai_compatible() -> Model:
    base = os.environ.get("PQ_LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    model = os.environ.get("PQ_LLM_MODEL", "qwen2.5-coder:3b")
    key = os.environ.get("PQ_LLM_API_KEY", "")

    def ask(prompt: str) -> str:
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2})
        headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
        request = urllib.request.Request(f"{base}/chat/completions", body.encode(), headers)
        with urllib.request.urlopen(request, timeout=300) as response:
            return str(json.load(response)["choices"][0]["message"]["content"])

    return ask


def generate(items: list[dict[str, str]], model: Model) -> str:
    return model(PROMPT.format(inventory=json.dumps(items, indent=1)))
