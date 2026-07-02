"""Command-line entry point for agentflow."""

from __future__ import annotations

import argparse
import json
from typing import Any

from agentflow.runner import run


def _format_value(value: Any) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, sort_keys=True)


def render_trace(trace: dict[str, Any]) -> str:
    lines = [f"Task: {trace['task']}"]

    for iteration in trace["iterations"]:
        lines.append("")
        lines.append(f"Attempt {iteration['attempt']}")
        lines.append("Steps:")
        for step in iteration["steps"]:
            tool = step["tool_name"] or "none"
            tool_input = step["tool_input"] or ""
            suffix = f" [{tool}: {tool_input}]" if step["tool_name"] else ""
            lines.append(f"  {step['id']}. {step['description']}{suffix}")

        if iteration["tool_calls"]:
            lines.append("Tool calls:")
            for call in iteration["tool_calls"]:
                output = _format_value(call["output"])
                lines.append(
                    f"  - {call['tool_name']}({call['input']!r}) -> {output}"
                )
        else:
            lines.append("Tool calls: none")

        verdict = iteration["verifier"]
        status = "passed" if verdict["passed"] else "failed"
        lines.append(f"Verifier: {status} - {verdict['reason']}")

    lines.append("")
    lines.append("Final answer:")
    lines.append(trace["final_answer"])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a deterministic agent loop.")
    parser.add_argument("task", help="Task for the agent loop to process.")
    args = parser.parse_args()

    trace = run(args.task)
    print(render_trace(trace))


if __name__ == "__main__":
    main()
