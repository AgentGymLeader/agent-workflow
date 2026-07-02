from agentflow import run


def test_run_returns_complete_trace_and_final_answer() -> None:
    trace = run("add 2 and 3 then count the words in the result")

    assert trace["task"] == "add 2 and 3 then count the words in the result"
    assert trace["final_answer"]
    assert trace["verifier_verdict"]["passed"] is True
    assert [call["tool_name"] for call in trace["tool_calls"]] == [
        "calculator",
        "text_stats",
    ]
    assert trace["steps"][0]["tool_name"] == "calculator"
    assert len(trace["iterations"]) == 1
