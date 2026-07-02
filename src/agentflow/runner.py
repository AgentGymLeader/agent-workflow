"""Top-level orchestration for the agent loop."""

from __future__ import annotations

from typing import Any

from agentflow.executor import Executor
from agentflow.llm import LLMClient, StubLLMClient
from agentflow.planner import Planner
from agentflow.verifier import Verifier


def run(
    task: str,
    *,
    llm_client: LLMClient | None = None,
    verifier: Verifier | None = None,
) -> dict[str, Any]:
    """Run the bounded agent loop and return a structured trace."""

    client = llm_client or StubLLMClient()
    active_verifier = verifier or Verifier()
    max_attempts = active_verifier.max_attempts
    iterations: list[dict[str, Any]] = []

    final_answer = ""
    verifier_verdict: dict[str, Any] | None = None

    for attempt_index in range(max_attempts):
        planner = Planner(client)
        executor = Executor()
        steps = planner.plan(task)
        execution = executor.execute(steps)
        final_answer = execution["final_answer"]

        verdict = active_verifier.verify(
            task=task,
            execution=execution,
            attempt=attempt_index,
        )
        verifier_verdict = verdict.to_dict()
        iterations.append(
            {
                "attempt": attempt_index + 1,
                "steps": execution["steps"],
                "tool_calls": execution["tool_calls"],
                "final_answer": final_answer,
                "verifier": verifier_verdict,
            }
        )

        if verdict.passed or not verdict.retry_requested:
            break

    last_iteration = iterations[-1]
    return {
        "task": task,
        "steps": last_iteration["steps"],
        "tool_calls": [
            call for iteration in iterations for call in iteration["tool_calls"]
        ],
        "verifier_verdict": verifier_verdict,
        "final_answer": final_answer,
        "iterations": iterations,
    }
