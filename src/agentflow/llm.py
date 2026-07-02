"""LLM client protocol and deterministic stub implementation."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from typing import Protocol


class LLMClient(Protocol):
    """Minimal completion interface used by the planner."""

    def complete(self, prompt: str) -> str:
        """Return a completion for the given prompt."""


class StubLLMClient:
    """Deterministic client for tests and local demos."""

    def __init__(self, scripted_responses: Iterable[str] | None = None) -> None:
        self._scripted_responses = list(scripted_responses or [])

    def complete(self, prompt: str) -> str:
        if self._scripted_responses:
            return self._scripted_responses.pop(0)

        if prompt.startswith("PLAN"):
            task = _extract_task(prompt)
            return json.dumps(_plan_for_task(task))

        return ""


def _extract_task(prompt: str) -> str:
    marker = "Task:"
    if marker not in prompt:
        return prompt.strip()
    return prompt.split(marker, 1)[1].strip()


def _plan_for_task(task: str) -> list[dict[str, str | None]]:
    lower = task.lower()
    numbers = re.findall(r"-?\d+(?:\.\d+)?", task)

    if _mentions_addition(lower) and len(numbers) >= 2:
        expression = " + ".join(numbers[:2])
        steps: list[dict[str, str | None]] = [
            {
                "description": f"Add {numbers[0]} and {numbers[1]}",
                "tool_name": "calculator",
                "tool_input": expression,
            }
        ]
        if "count" in lower or "words" in lower or "stats" in lower:
            steps.append(
                {
                    "description": (
                        "Count words and characters in the calculation result"
                    ),
                    "tool_name": "text_stats",
                    "tool_input": "$previous",
                }
            )
        return steps

    if any(word in lower for word in ("count", "words", "characters", "stats")):
        return [
            {
                "description": "Count words and characters in the task text",
                "tool_name": "text_stats",
                "tool_input": task,
            }
        ]

    return [
        {
            "description": "Record the task as the final response",
            "tool_name": None,
            "tool_input": task,
        }
    ]


def _mentions_addition(text: str) -> bool:
    return any(word in text for word in ("add", "sum", "plus", "+"))
