"""Bounded verifier for agent results."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Verification:
    passed: bool
    retry_requested: bool
    reason: str
    attempt: int

    def to_dict(self) -> dict[str, bool | int | str]:
        return {
            "passed": self.passed,
            "retry_requested": self.retry_requested,
            "reason": self.reason,
            "attempt": self.attempt,
        }


class Verifier:
    """Checks the final answer and permits at most one retry by default."""

    def __init__(self, max_retries: int = 1) -> None:
        if max_retries < 0:
            raise ValueError("max_retries must be zero or greater.")
        self.max_retries = max_retries

    @property
    def max_attempts(self) -> int:
        return self.max_retries + 1

    def verify(
        self,
        *,
        task: str,
        execution: dict[str, Any],
        attempt: int,
    ) -> Verification:
        final_answer = str(execution.get("final_answer", "")).strip()
        if final_answer:
            return Verification(
                passed=True,
                retry_requested=False,
                reason="Final answer is present.",
                attempt=attempt + 1,
            )

        can_retry = attempt < self.max_retries
        return Verification(
            passed=False,
            retry_requested=can_retry,
            reason=(
                "Final answer was empty; retry requested."
                if can_retry
                else "Final answer was empty; retry limit reached."
            ),
            attempt=attempt + 1,
        )
