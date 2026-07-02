from agentflow.llm import StubLLMClient
from agentflow.planner import Planner


def test_planner_produces_expected_steps_for_sample_task() -> None:
    planner = Planner(StubLLMClient())

    steps = planner.plan("add 2 and 3 then count the words in the result")

    assert [step.tool_name for step in steps] == ["calculator", "text_stats"]
    assert [step.tool_input for step in steps] == ["2 + 3", "$previous"]
    assert steps[0].description == "Add 2 and 3"
