from __future__ import annotations

from collections.abc import AsyncGenerator, Generator
from typing import Any

# pyrefly: ignore [missing-import]
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)

# pyrefly: ignore [missing-import]
from langchain_ollama import ChatOllama

from .env import EnvConfig


class LangChainClient:
    """LangChain ChatOllama wrapper engine for local model execution."""

    def __init__(
        self,
        host_url: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
    ):
        self.host_url = host_url or EnvConfig.get_ollama_host()
        self.model = model or EnvConfig.get_ollama_model()
        self.temperature = (
            temperature if temperature is not None else EnvConfig.get_temperature()
        )

        self._llm = ChatOllama(
            model=self.model,
            base_url=self.host_url,
            temperature=self.temperature,
        )

    def convert_messages(
        self, messages_dict: list[dict[str, str]]
    ) -> list[BaseMessage]:
        """Convert standard dict messages into LangChain message objects."""
        lc_messages: list[BaseMessage] = []
        for msg in messages_dict:
            role = msg.get("role")
            content = msg.get("content", "")

            if role == "user":
                lc_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))
            elif role == "system":
                lc_messages.append(SystemMessage(content=content))

        return lc_messages

    def stream_chat(
        self, messages_dict: list[dict[str, str]]
    ) -> Generator[str, None, None]:
        """Synchronous streaming token generator using ChatOllama.stream()."""
        lc_messages = self.convert_messages(messages_dict)
        for chunk in self._llm.stream(lc_messages):
            if chunk.content:
                yield str(chunk.content)

    async def astream_chat(
        self, messages_dict: list[dict[str, str]]
    ) -> AsyncGenerator[str, Any]:
        """Asynchronous streaming token generator using ChatOllama.astream()."""
        lc_messages = self.convert_messages(messages_dict)
        async for chunk in self._llm.astream(lc_messages):
            if chunk.content:
                yield str(chunk.content)
