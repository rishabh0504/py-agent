from __future__ import annotations

import json
import re
from collections.abc import AsyncGenerator, Generator
from typing import Any

# pyrefly: ignore [missing-import]
from langchain_core.messages import HumanMessage, SystemMessage

from .langchain_llm import LangChainLLMEngine
from .logger import get_logger

log = get_logger("langchain_streamer")


class LangChainStreamer:
    """Decoupled Streaming Token Processor with Agent Tool Loop execution."""

    def __init__(self, llm_engine: LangChainLLMEngine):
        self.engine = llm_engine
        self._is_stopped = False

    def stop(self):
        """Signal streamer to interrupt token processing."""
        log.info("Streamer stop requested by user.")
        self._is_stopped = True

    def _parse_raw_tool_json(self, text: str) -> dict[str, Any] | None:
        """Parse raw JSON tool calls embedded anywhere in streamed text (e.g. inside code fences or intro text)."""
        cleaned = text.strip()
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if match:
            json_candidate = match.group(0)
            try:
                data = json.loads(json_candidate)
                if isinstance(data, dict) and ("name" in data or "tool" in data):
                    return data
            except json.JSONDecodeError:
                pass
        return None

    def stream_chat(
        self, messages_dict: list[dict[str, str]]
    ) -> Generator[str, None, None]:
        """Synchronous streaming token generator with automatic Tool Execution Loop."""
        self._is_stopped = False
        lc_messages = self.engine.convert_messages(messages_dict)
        runnable = self.engine.get_runnable()

        log.info(
            "Starting LLM stream with %d message(s) in payload.",
            len(lc_messages),
        )
        if messages_dict:
            last_user_msg = messages_dict[-1].get("content", "")
            log.info("Latest User Input: '%s'", last_user_msg[:120])

        total_chars = 0
        buffered_text = ""
        tool_call_requests = []

        for chunk in runnable.stream(lc_messages):
            if self._is_stopped:
                log.info("LLM stream interrupted after %d chars.", total_chars)
                break

            # 1. Native LangChain tool_calls attribute
            if hasattr(chunk, "tool_calls") and chunk.tool_calls:
                log.info("[LLM TOOL CALL DETECTED] %s", chunk.tool_calls)
                for tc in chunk.tool_calls:
                    tool_call_requests.append(
                        (tc.get("name"), tc.get("args", {}), tc.get("id", ""))
                    )

            if chunk.content:
                text_chunk = str(chunk.content)
                buffered_text += text_chunk

        # Check if buffered text contains raw tool call JSON
        if not tool_call_requests and buffered_text:
            raw_tool = self._parse_raw_tool_json(buffered_text)
            if raw_tool:
                t_name = raw_tool.get("name") or raw_tool.get("tool")
                t_args = (
                    raw_tool.get("arguments")
                    if raw_tool.get("arguments") is not None
                    else (raw_tool.get("args") or {})
                )
                log.info(
                    "[LLM RAW JSON TOOL CALL DETECTED] Name: %s, Args: %s",
                    t_name,
                    t_args,
                )
                tool_call_requests.append((t_name, t_args, "call_1"))

        # If tools were requested, execute them and re-run LLM stream for final natural language answer!
        if tool_call_requests and not self._is_stopped:
            for t_name, t_args, _t_id in tool_call_requests:
                if not t_name:
                    continue
                tool_result_str = self.engine.execute_tool_call(t_name, t_args)

                # Add tool message result into payload as HumanMessage context for full LLM compatibility
                lc_messages.append(
                    HumanMessage(
                        content=f"[TOOL RESULT for '{t_name}']:\n{tool_result_str}"
                    )
                )

            lc_messages.append(
                SystemMessage(
                    content="Summarize the tool output results clearly in a user-friendly natural language response. Do NOT output raw tool call JSON."
                )
            )

            log.info(
                "Re-invoking base LLM stream after tool execution to generate final answer..."
            )

            # Use base_llm (without tool binding) for second pass to guarantee natural language output
            for chunk in self.engine.base_llm.stream(lc_messages):
                if self._is_stopped:
                    break
                if chunk.content:
                    text_chunk = str(chunk.content)
                    total_chars += len(text_chunk)
                    yield text_chunk
        else:
            # Yield normal streaming output
            if buffered_text:
                total_chars += len(buffered_text)
                yield buffered_text

        log.info(
            "[LLM STREAM COMPLETED] Successfully generated %d chars.",
            total_chars,
        )

    async def astream_chat(
        self, messages_dict: list[dict[str, str]]
    ) -> AsyncGenerator[str, Any]:
        """Asynchronous streaming token generator."""
        self._is_stopped = False
        lc_messages = self.engine.convert_messages(messages_dict)
        runnable = self.engine.get_runnable()

        total_chars = 0
        async for chunk in runnable.astream(lc_messages):
            if self._is_stopped:
                break
            if chunk.content:
                text_chunk = str(chunk.content)
                total_chars += len(text_chunk)
                yield text_chunk

        log.info("[ASYNC LLM STREAM COMPLETED] Total chars: %d", total_chars)
