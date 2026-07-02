"""Step executor for the agent loop."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from agentflow.planner import Step
from agentflow.tools import ToolRegistry, default_tool_registry


@dataclass(frozen=True)
class ToolCall:
    step_id: int
    tool_name: str
    input: str
    output: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "step_id": self.step_id,
            "tool_name": self.tool_name,
            "input": self.input,
            "output": self.output,
        }


class Executor:
    """Runs planned steps and records tool calls."""

    def __init__(self, registry: ToolRegistry | None = None) -> None:
        self._registry = registry or default_tool_registry()

    def execute(self, steps: list[Step]) -> dict[str, Any]:
        tool_calls: list[ToolCall] = []
        previous_text = ""

        for step in steps:
            if not step.tool_name:
                previous_text = step.description
                continue

            tool_input = self._resolve_input(step.tool_input or "", previous_text)
            output = self._registry.invoke(step.tool_name, tool_input)
            tool_call = ToolCall(
                step_id=step.id,
                tool_name=step.tool_name,
                input=tool_input,
                output=output,
            )
            tool_calls.append(tool_call)
            previous_text = _output_to_text(output)

        return {
            "steps": [step.to_dict() for step in steps],
            "tool_calls": [call.to_dict() for call in tool_calls],
            "final_answer": _final_answer(tool_calls, previous_text),
        }

    @staticmethod
    def _resolve_input(tool_input: str, previous_text: str) -> str:
        if tool_input == "$previous":
            return previous_text
        return tool_input


def _output_to_text(output: dict[str, Any]) -> str:
    if "result" in output:
        return str(output["result"])
    if "text" in output:
        return str(output["text"])
    if {"words", "characters", "lines"}.issubset(output):
        return (
            f"{output['words']} words, {output['characters']} characters, "
            f"{output['lines']} lines"
        )
    return str(output)


def _final_answer(tool_calls: list[ToolCall], previous_text: str) -> str:
    if not tool_calls:
        return previous_text

    parts: list[str] = []
    for call in tool_calls:
        if call.tool_name == "calculator":
            parts.append(f"calculator => {call.output['result']}")
        elif call.tool_name == "text_stats":
            parts.append(
                "text_stats => "
                f"{call.output['words']} words, "
                f"{call.output['characters']} characters, "
                f"{call.output['lines']} lines"
            )
        else:
            parts.append(f"{call.tool_name} => {_output_to_text(call.output)}")

    return "; ".join(parts)
