"""LangChain summary memory scoped to one Streamlit session."""

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage


class SessionSummaryMemory:
    def __init__(self, llm, max_recent_messages: int = 6):
        if max_recent_messages < 2:
            raise ValueError("Keep at least one complete user/assistant turn.")
        self.llm = llm
        self.max_recent_messages = max_recent_messages
        self.summary = ""
        self.messages: list[BaseMessage] = []

    def load_memory_variables(self, inputs: dict) -> dict[str, list[BaseMessage]]:
        history = list(self.messages)
        if self.summary:
            history.insert(
                0,
                SystemMessage(content=f"Summary of earlier turns: {self.summary}"),
            )
        return {"chat_history": history}

    def save_context(self, inputs: dict, outputs: dict) -> None:
        if "input" not in inputs or "output" not in outputs:
            raise ValueError("Session memory requires 'input' and 'output' values.")

        self.messages.extend(
            [
                HumanMessage(content=str(inputs["input"])),
                AIMessage(content=str(outputs["output"])),
            ]
        )
        if len(self.messages) <= self.max_recent_messages:
            return

        summarize_count = len(self.messages) - self.max_recent_messages
        summarize_count -= summarize_count % 2
        if summarize_count == 0:
            return

        older_messages = self.messages[:summarize_count]
        response = self.llm.invoke(
            [
                SystemMessage(
                    content=(
                        "Summarize the preceding travel-planning conversation for "
                        "use later in this same session. Retain stable user "
                        "preferences and relevant trip details. Do not add facts "
                        "that were not stated."
                    )
                ),
                SystemMessage(
                    content=f"Existing summary: {self.summary or 'None'}"
                ),
                *older_messages,
            ]
        )
        self.summary = str(response.content)
        self.messages = self.messages[summarize_count:]


def create_session_memory(llm) -> SessionSummaryMemory:
    return SessionSummaryMemory(llm)
