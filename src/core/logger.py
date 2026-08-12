from __future__ import annotations

import logging
import os
import sys

# pyrefly: ignore [missing-import]
from colorlog import ColoredFormatter

# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()


LOG_NAME = "lokal_ai"


def setup_logger(
    name: str = LOG_NAME,
    log_file: str = "lokal_ai.log",
) -> logging.Logger:
    """Configure and return the application logger."""

    logger = logging.getLogger(name)

    # Avoid duplicate handlers when setup_logger() is called multiple times.
    if logger.handlers:
        return logger

    log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    logger.setLevel(log_level)
    logger.propagate = False

    # ------------------------------------------------------------------
    # Console logger
    # ------------------------------------------------------------------

    console_formatter = ColoredFormatter(
        "%(log_color)s[%(asctime)s] [%(levelname)s] [%(name)s]%(reset)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        },
        reset=True,
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)

    logger.addHandler(console_handler)

    # ------------------------------------------------------------------
    # File logger
    # ------------------------------------------------------------------

    try:
        file_formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = logging.FileHandler(
            log_file,
            encoding="utf-8",
        )

        file_handler.setLevel(log_level)
        file_handler.setFormatter(file_formatter)

        logger.addHandler(file_handler)

    except OSError:
        # Logging should never prevent the application from starting.
        logger.warning(
            "Unable to create log file: %s",
            log_file,
        )

    return logger


# Main application logger
logger = setup_logger(LOG_NAME)


def get_logger(module_name: str) -> logging.Logger:
    """Return a child logger for a specific module."""

    return logging.getLogger(f"{LOG_NAME}.{module_name}")
