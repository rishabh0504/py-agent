from __future__ import annotations

# pyrefly: ignore [missing-import]
from PySide6.QtCore import QThread, Signal

from .langchain_client import LangChainClient


class LangChainRunnerWorker(QThread):
    """PySide6 QThread worker executing LangChain ChatOllama streaming in background."""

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
        if system_prompt:
            self.messages.insert(0, {"role": "system", "content": system_prompt})

        self._is_stopped = False

    def stop(self):
        self._is_stopped = True

    def run(self):
        full_text = ""
        try:
            client = LangChainClient(host_url=self.host_url, model=self.model)

            for token in client.stream_chat(self.messages):
                if self._is_stopped:
                    break
                full_text += token
                self.token_received.emit(token)

            if not self._is_stopped:
                self.finished_signal.emit(full_text, "")
            else:
                self.finished_signal.emit(full_text, "Stopped by user")

        except Exception as e:  # noqa: BLE001
            self.finished_signal.emit("", str(e))
