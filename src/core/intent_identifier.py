from __future__ import annotations

# pyrefly: ignore [missing-import]
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# pyrefly: ignore [missing-import]
from langchain_ollama import ChatOllama

from ..prompts.intent_dentifier import INTENT_IDENTIFIER_SYSTEM_PROMPT
from .env import EnvConfig
from .logger import get_logger

log = get_logger("intent_identifier")


class IntentIdentifierEngine:
    """Decoupled Intent Identification Engine.

    Runs a fast pre-pass on conversation history (last 5 messages) + system prompt
    WITHOUT tool binding to identify primary intent before handoff to the main LLM.
    """

    def __init__(self, host_url: str | None = None, model: str | None = None):
        self.host_url = host_url or EnvConfig.get_ollama_host()
        self.model = model or EnvConfig.get_ollama_model()

        # Decoupled ChatOllama instance WITHOUT tools bound
        self._llm = ChatOllama(
            model=self.model,
            base_url=self.host_url,
            temperature=0.1,  # Low temperature for deterministic classification
        )

    def identify_intent(
        self, messages_history: list[dict[str, str]]
    ) -> tuple[str, str]:
        """Analyze last 5 messages and identify user request intent.

        Returns:
            Tuple of (identified_intent, formatted_intent_block)
        """
        # Take at most the last 5 conversation messages
        recent_history = messages_history[-5:] if messages_history else []

        lc_messages = [SystemMessage(content=INTENT_IDENTIFIER_SYSTEM_PROMPT)]

        for msg in recent_history:
            role = msg.get("role")
            content = msg.get("content", "")
            if role == "user":
                lc_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))

        log.info(
            "Running intent identification on %d recent message(s)...",
            len(recent_history),
        )

        try:
            response = self._llm.invoke(lc_messages)
            res_text = str(response.content).strip()

            intent = "General Task"
            user_request = ""

            for line in res_text.splitlines():
                if line.startswith("Identified Intent:"):
                    intent = line.replace("Identified Intent:", "").strip()
                elif line.startswith("User Request:"):
                    user_request = line.replace("User Request:", "").strip()

            log.info(
                "[INTENT IDENTIFIED] Intent: '%s' | Request: '%s'", intent, user_request
            )

            intent_block = (
                f"\n\n[PRIMARY USER INTENT: {intent}]\n"
                f"Focus your response specifically on achieving this intent effectively."
            )
            return intent, intent_block

        except Exception as e:  # noqa: BLE001
            log.warning("Intent identification pre-pass failed (%s). Continuing...", e)
            return "General Task", ""
