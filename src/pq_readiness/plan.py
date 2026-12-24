"""Migration plan: an LLM turns the ranked inventory into steps. Only the inventory is sent, never file contents.

Any OpenAI-compatible endpoint works; the default is a local Ollama:
  PQ_LLM_BASE_URL (default http://localhost:11434/v1), PQ_LLM_MODEL (default qwen2.5-coder:3b), PQ_LLM_API_KEY.
"""

from __future__ import annotations

import http.client
import json
import os
import urllib.request
from collections.abc import Callable

from .keys import LEAK_FIX, KeyItem
from .libraries import Library
from .runtimes import Runtime
from .scanner import Finding

Model = Callable[[str], str]


class AnswerError(Exception):
    """The model endpoint did not answer with a text message."""


def inventory(
    findings: list[Finding],
    libraries: list[Library],
    keys: list[KeyItem] | None = None,
    runtimes: list[Runtime] | None = None,
) -> list[dict[str, str]]:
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
            "fix": f"{lib.action} ({lib.note})",
        }
        for lib in libraries
        if lib.needs_action
    ]
    items += [
        {
            "id": "",
            "category": "runtime",
            "severity": "medium",
            "what": f"{r.label} {r.version}: no ML-KEM / ML-DSA",
            "where": r.file,
            "fix": r.action,
        }
        for r in runtimes or []
        if r.needs_action
    ]
    items += [
        {
            "id": "",
            "category": "key",
            "severity": "high",
            "what": f"{k.label} in the repository",
            "where": k.path,
            "fix": LEAK_FIX,
        }
        for k in keys or []
        if k.leak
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
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                answer = response.read()
        except OSError:  # unreachable; includes RemoteDisconnected, which is an HTTPException too
            raise
        except http.client.HTTPException as error:  # its text can quote the answer
            raise AnswerError("no valid HTTP answer from the model endpoint") from error
        return _message_text(answer)

    return ask


def _message_text(answer: bytes) -> str:
    """The text of a chat completion; errors never quote the answer, which can be long."""
    try:
        text = json.loads(answer)["choices"][0]["message"]["content"]
    except (ValueError, RecursionError) as error:  # invalid JSON, invalid UTF-8 or nested too deeply
        raise AnswerError("the model's answer is not JSON") from error
    except (KeyError, IndexError, TypeError) as error:
        raise AnswerError("the model's answer has no text message") from error
    if not isinstance(text, str) or not text.strip():
        raise AnswerError("the model's answer has no text message")
    return text.encode(errors="replace").decode()  # a lone surrogate cannot be written to a file


def generate(items: list[dict[str, str]], model: Model) -> str:
    return model(PROMPT.format(inventory=json.dumps(items, indent=1)))


def check_grounding(plan: str, items: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    """(ids the plan invents, high-severity ids the plan leaves out)."""
    import re

    known = {i["id"] for i in items}
    mentioned = set(re.findall(r"\bF\d+\b", plan))
    invented = sorted(mentioned - known, key=lambda x: int(x[1:]))
    missing = [i["id"] for i in items if i["severity"] == "high" and i["id"] not in mentioned]
    return invented, missing


def with_grounding_note(plan: str, items: list[dict[str, str]]) -> tuple[str, bool]:
    """The plan plus a coverage note when it isn't grounded; the flag says whether it is."""
    invented, missing = check_grounding(plan, items)
    if not invented and not missing:
        return plan, True
    note = ["", "---", "", "**Coverage check (added by pq-readiness):**"]
    if invented:
        note.append(
            f"- The plan refers to ids that are not in the inventory: {', '.join(invented)}. Ignore those parts."
        )
    for item_id in missing:
        item = next(i for i in items if i["id"] == item_id)
        note.append(f"- Not covered: {item_id} {item['what']} at {item['where']}. Fix: {item['fix']}")
    return plan.rstrip() + "\n" + "\n".join(note) + "\n", False
