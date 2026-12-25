import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from travel_planner.memory import SessionSummaryMemory


class FakeLLM:
    def __init__(self):
        self.calls = []

    def invoke(self, messages):
        self.calls.append(messages)
        return AIMessage(content="Prefers direct, shorter trips.")


def test_session_memory_keeps_recent_turns_and_summarizes_older_ones():
    llm = FakeLLM()
    memory = SessionSummaryMemory(llm, max_recent_messages=4)

    for turn in range(3):
        memory.save_context(
            {"input": f"user turn {turn}"},
            {"output": f"assistant turn {turn}"},
        )

    history = memory.load_memory_variables({"input": "next"})["chat_history"]

    assert memory.summary == "Prefers direct, shorter trips."
    assert len(llm.calls) == 1
    assert len(history) == 5
    assert isinstance(history[0], SystemMessage)
    assert "Prefers direct, shorter trips." in history[0].content
    assert isinstance(history[1], HumanMessage)
    assert history[1].content == "user turn 1"


def test_session_memory_rejects_incomplete_context():
    memory = SessionSummaryMemory(FakeLLM())

    with pytest.raises(ValueError, match="requires 'input' and 'output'"):
        memory.save_context({"input": "hello"}, {})


def test_summary_failure_does_not_discard_recent_messages():
    class FailingLLM:
        def invoke(self, messages):
            raise RuntimeError("summary request failed")

    memory = SessionSummaryMemory(FailingLLM(), max_recent_messages=2)
    memory.save_context({"input": "one"}, {"output": "answer one"})

    with pytest.raises(RuntimeError, match="summary request failed"):
        memory.save_context({"input": "two"}, {"output": "answer two"})

    assert len(memory.messages) == 4
