from __future__ import annotations

import os

# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

# Load environment variables from .env on import
load_dotenv()


class EnvConfig:
    """Environment configuration mapping values from .env."""

    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "gemma3:4b")
    try:
        LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    except ValueError:
        LLM_TEMPERATURE = 0.7

    @classmethod
    def get_ollama_host(cls) -> str:
        return os.getenv("OLLAMA_HOST", cls.OLLAMA_HOST)

    @classmethod
    def get_ollama_model(cls) -> str:
        return os.getenv("OLLAMA_MODEL", cls.OLLAMA_MODEL)

    @classmethod
    def get_temperature(cls) -> float:
        try:
            return float(os.getenv("LLM_TEMPERATURE", str(cls.LLM_TEMPERATURE)))
        except ValueError:
            return 0.7
