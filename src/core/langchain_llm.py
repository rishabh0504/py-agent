from __future__ import annotations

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

from ..tools.db.sqlite_tool import get_db_schema, query_workspace_db
from ..tools.explore.workspace_discover import workspace_discover
from ..tools.git.git_tools import git_tool_command_generation
from ..tools.shell_executor.terminal_executor import terminal_executor
from .env import EnvConfig
from .logger import get_logger

log = get_logger("langchain_llm")


class LangChainLLMEngine:
    """Core LangChain LLM Factory & Tool Loop Integration Engine."""

    def __init__(
        self,
        host_url: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        system_prompt: str | None = None,
        bind_tools: bool | None = None,
    ):
        self.host_url = host_url or EnvConfig.get_ollama_host()
        self.model = model or EnvConfig.get_ollama_model()
        self.temperature = (
            temperature if temperature is not None else EnvConfig.get_temperature()
        )
        self.system_prompt = system_prompt or EnvConfig.get_system_prompt()
        self.bind_tools = (
            bind_tools if bind_tools is not None else EnvConfig.get_bind_tools()
        )

        log.info(
            "Initializing LangChain ChatOllama engine (model='%s', host='%s', temp=%.2f, bind_tools=%s)",
            self.model,
            self.host_url,
            self.temperature,
            self.bind_tools,
        )

        self.tools_map = {
            "get_db_schema": get_db_schema,
            "query_workspace_db": query_workspace_db,
            "terminal_executor": terminal_executor,
            "workspace_discover": workspace_discover,
            "git_tool_command_generation": git_tool_command_generation,
        }

        self.base_llm = ChatOllama(
            model=self.model,
            base_url=self.host_url,
            temperature=self.temperature,
        )

        if self.bind_tools:
            try:
                log.info(
                    "Binding %d interactive tools to ChatOllama...",
                    len(self.tools_map),
                )
                self._llm = self.base_llm.bind_tools(list(self.tools_map.values()))
            except Exception as e:  # noqa: BLE001
                log.warning(
                    "Model '%s' failed tool binding (%s). Falling back to base LLM.",
                    self.model,
                    e,
                )
                self._llm = self.base_llm
        else:
            self._llm = self.base_llm

    def convert_messages(
        self, messages_dict: list[dict[str, str]]
    ) -> list[BaseMessage]:
        """Convert standard dict payloads into native LangChain BaseMessage objects."""
        lc_messages: list[BaseMessage] = []

        if self.system_prompt:
            lc_messages.append(SystemMessage(content=self.system_prompt))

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

    def execute_tool_call(self, tool_name: str, tool_args: dict[str, Any]) -> str:
        """Execute a tool request and return the result string."""
        log.info(
            "[AGENT TOOL LOOP] Executing tool '%s' with args: %s",
            tool_name,
            tool_args,
        )
        tool_func = self.tools_map.get(tool_name)
        if not tool_func:
            err = f"Unknown tool name: '{tool_name}'"
            log.error("[AGENT TOOL LOOP ERROR] %s", err)
            return err

        try:
            res = tool_func.invoke(tool_args)
            log.info(
                "[AGENT TOOL LOOP SUCCESS] Tool '%s' returned response.",
                tool_name,
            )
            return str(res)
        except Exception as e:  # noqa: BLE001
            err = f"Error executing tool '{tool_name}': {e}"
            log.error("[AGENT TOOL LOOP ERROR] %s", err)
            return err

    def get_runnable(self):
        """Return configured ChatOllama runnable."""
        return self._llm
