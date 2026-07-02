from agentflow.verifier import Verifier


def test_verifier_requests_one_retry_then_halts() -> None:
    verifier = Verifier(max_retries=1)
    execution = {"final_answer": ""}
    verdicts = []

    for attempt in range(verifier.max_attempts):
        verdict = verifier.verify(
            task="return something",
            execution=execution,
            attempt=attempt,
        )
        verdicts.append(verdict)
        if not verdict.retry_requested:
            break

    assert len(verdicts) == 2
    assert verdicts[0].retry_requested is True
    assert verdicts[1].retry_requested is False
    assert verdicts[1].reason == "Final answer was empty; retry limit reached."
