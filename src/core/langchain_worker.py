from __future__ import annotations

# pyrefly: ignore [missing-import]
from PySide6.QtCore import QThread, Signal

from .intent_identifier import IntentIdentifierEngine
from .langchain_llm import LangChainLLMEngine
from .langchain_streamer import LangChainStreamer
from .logger import get_logger

log = get_logger("langchain_worker")


class LangChainRunnerWorker(QThread):
    """PySide6 QThread worker executing Intent Identification and LangChain streaming in the background."""

    token_received = Signal(str)
    finished_signal = Signal(str, str)  # (full_text, error_msg)

    def __init__(
        self,
        host_url: str,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str | None = None,
    ):
        super().__init__()
        self.host_url = host_url
        self.model = model
        self.messages = list(messages)
        self.system_prompt = system_prompt

        # Safely schedule deletion when thread finishes to prevent SIGABRT crash
        self.finished.connect(self.deleteLater)

        self.engine = LangChainLLMEngine(
            host_url=self.host_url,
            model=self.model,
            system_prompt=self.system_prompt,
        )
        self.streamer = LangChainStreamer(self.engine)

    def stop(self):
        """Request streaming cancellation."""
        log.info("Worker stop requested.")
        self.streamer.stop()

    def run(self):
        full_text = ""
        log.info("LangChainRunnerWorker thread started.")
        try:
            # 1. Run decoupled Intent Identification stage on last 5 messages
            intent_engine = IntentIdentifierEngine(
                host_url=self.host_url, model=self.model
            )
            intent, intent_block = intent_engine.identify_intent(self.messages)

            if intent_block:
                self.engine.system_prompt = (
                    self.engine.system_prompt or ""
                ) + intent_block

            log.info(
                "Starting main streaming stage with identified intent: '%s'",
                intent,
            )

            # 2. Main LLM Tool Loop & Streaming stage
            for token in self.streamer.stream_chat(self.messages):
                if self.streamer._is_stopped:
                    break
                full_text += token
                self.token_received.emit(token)

            if not self.streamer._is_stopped:
                log.info(
                    "Worker execution completed cleanly (%d chars).",
                    len(full_text),
                )
                self.finished_signal.emit(full_text, "")
            else:
                log.info("Worker execution stopped by user.")
                self.finished_signal.emit(full_text, "Stopped by user")

        except Exception as e:  # noqa: BLE001
            log.error("Worker thread failed with exception: %s", e)
            self.finished_signal.emit("", str(e))
