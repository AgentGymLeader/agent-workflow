"""Planner that converts a task into executable steps."""

from __future__ import annotations

import json
from dataclasses import dataclass

from agentflow.llm import LLMClient, StubLLMClient


@dataclass(frozen=True)
class Step:
    id: int
    description: str
    tool_name: str | None = None
    tool_input: str | None = None

    def to_dict(self) -> dict[str, str | int | None]:
        return {
            "id": self.id,
            "description": self.description,
            "tool_name": self.tool_name,
            "tool_input": self.tool_input,
        }


class Planner:
    """Asks an LLM-like client for a small JSON plan."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm_client = llm_client or StubLLMClient()

    def plan(self, task: str) -> list[Step]:
        prompt = (
            "PLAN\n"
            "Return a JSON list of steps with description, tool_name, and "
            "tool_input fields.\n"
            f"Task: {task}"
        )
        raw_plan = self._llm_client.complete(prompt)
        records = json.loads(raw_plan)
        if not isinstance(records, list):
            raise ValueError("Planner response must be a JSON list.")

        steps: list[Step] = []
        for index, record in enumerate(records, start=1):
            if not isinstance(record, dict):
                raise ValueError("Each planner step must be a JSON object.")
            description = record.get("description")
            if not isinstance(description, str) or not description:
                raise ValueError("Each planner step needs a description.")

            tool_name = record.get("tool_name")
            tool_input = record.get("tool_input")
            if tool_name is not None and not isinstance(tool_name, str):
                raise ValueError("tool_name must be a string or null.")
            if tool_input is not None and not isinstance(tool_input, str):
                raise ValueError("tool_input must be a string or null.")

            steps.append(
                Step(
                    id=index,
                    description=description,
                    tool_name=tool_name,
                    tool_input=tool_input,
                )
            )

        return steps
