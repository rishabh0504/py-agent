import json
import urllib.error
import urllib.request

# pyrefly: ignore [missing-import]
from PySide6.QtCore import QThread, Signal


def fetch_ollama_models(host_url="http://localhost:11434"):
    """Fetch installed Ollama models from the specified host."""
    clean_host = host_url.rstrip("/")
    url = f"{clean_host}/api/tags"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                models = [
                    m.get("name") for m in data.get("models", []) if m.get("name")
                ]
                return True, models, "Connected successfully"
            return False, [], f"HTTP Status: {response.status}"
    except urllib.error.URLError as e:
        return False, [], f"Connection failed: {e.reason}"
    except Exception as e:  # noqa: BLE001
        return False, [], f"Error: {e!s}"


class OllamaStreamWorker(QThread):
    """Background worker thread to handle Ollama streaming chat without freezing GUI."""

    token_received = Signal(str)
    finished_signal = Signal(str, str)  # (full_text, error_message)

    def __init__(self, host_url, model, messages, system_prompt=None):
        super().__init__()
        self.host_url = host_url.rstrip("/")
        self.model = model
        self.messages = list(messages)
        if system_prompt and (
            not self.messages or self.messages[0].get("role") != "system"
        ):
            self.messages.insert(0, {"role": "system", "content": system_prompt})
        self._is_cancelled = False
        self._response = None

    def stop(self):
        self._is_cancelled = True
        if self._response:
            try:
                self._response.close()
            except Exception:  # noqa: S110, BLE001
                pass

    def run(self):
        url = f"{self.host_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": self.messages,
            "stream": True,
        }
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")

        full_response = ""
        error_msg = ""

        try:
            self._response = urllib.request.urlopen(req, timeout=60)
            while not self._is_cancelled:
                line = self._response.readline()
                if not line:
                    break
                try:
                    chunk = json.loads(line.decode("utf-8"))
                    message_obj = chunk.get("message", {})
                    token = message_obj.get("content", "")
                    if token:
                        full_response += token
                        self.token_received.emit(token)
                    if chunk.get("done", False):
                        break
                except json.JSONDecodeError:
                    continue
        except urllib.error.URLError as e:
            error_msg = f"Network error: {e.reason}"
        except Exception as e:  # noqa: BLE001
            if not self._is_cancelled:
                error_msg = f"Streaming error: {e!s}"
        finally:
            if self._response:
                try:
                    self._response.close()
                except Exception:  # noqa: S110, BLE001
                    pass

        self.finished_signal.emit(full_response, error_msg)
