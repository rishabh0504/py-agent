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
    SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", "workspace_data.db")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    SYSTEM_PROMPT: str = os.getenv(
        "SYSTEM_PROMPT",
        "You are Lokal-AI, an expert coding assistant powering local workspace automation.",
    )

    try:
        LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    except ValueError:
        LLM_TEMPERATURE = 0.7

    LLM_STREAMING_ENABLED: bool = (
        os.getenv("LLM_STREAMING_ENABLED", "true").lower() == "true"
    )

    BIND_TOOLS: bool = os.getenv("BIND_TOOLS", "false").lower() == "true"

    @classmethod
    def get_ollama_host(cls) -> str:
        return os.getenv("OLLAMA_HOST", cls.OLLAMA_HOST)

    @classmethod
    def get_ollama_model(cls) -> str:
        return os.getenv("OLLAMA_MODEL", cls.OLLAMA_MODEL)

    @classmethod
    def get_sqlite_db_path(cls) -> str:
        return os.getenv("SQLITE_DB_PATH", cls.SQLITE_DB_PATH)

    @classmethod
    def get_log_level(cls) -> str:
        return os.getenv("LOG_LEVEL", cls.LOG_LEVEL)

    @classmethod
    def get_system_prompt(cls) -> str:
        return os.getenv("SYSTEM_PROMPT", cls.SYSTEM_PROMPT)

    @classmethod
    def get_temperature(cls) -> float:
        try:
            return float(os.getenv("LLM_TEMPERATURE", str(cls.LLM_TEMPERATURE)))
        except ValueError:
            return 0.7

    @classmethod
    def get_bind_tools(cls) -> bool:
        return os.getenv("BIND_TOOLS", "false").lower() == "true"
