from agentflow.executor import Executor
from agentflow.planner import Step


def test_executor_invokes_registered_tool_and_captures_output() -> None:
    executor = Executor()
    result = executor.execute(
        [
            Step(
                id=1,
                description="Add two numbers",
                tool_name="calculator",
                tool_input="2 + 3",
            )
        ]
    )

    assert result["tool_calls"] == [
        {
            "step_id": 1,
            "tool_name": "calculator",
            "input": "2 + 3",
            "output": {"result": 5},
        }
    ]
    assert "calculator => 5" in result["final_answer"]
