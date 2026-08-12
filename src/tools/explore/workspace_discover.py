from __future__ import annotations

import os

# pyrefly: ignore [missing-import]
from langchain.tools import tool

from ...core.db_manager import db_manager
from ...core.logger import get_logger

log = get_logger("tools.discover")


@tool
def workspace_discover(path: str = ".") -> str:
    """Discover files and directories in the active attached workspace folder.

    Args:
        path: Directory path to discover.
    """
    active_path = db_manager.get_active_workspace_path()

    if not active_path and (not path or path == "."):
        log.info(
            "[TOOL CALL REJECTED] workspace_discover called with no attached workspace."
        )
        return (
            "No workspace folder is currently attached to this chat session. "
            "Please instruct the user to attach a workspace folder using the '+' icon above the chat box."
        )

    target_path = path if (path and path != ".") else active_path

    log.info("[TOOL CALL] Executing workspace_discover: path='%s'", target_path)

    try:
        entries = sorted(os.listdir(target_path))
        items = []
        for entry in entries:
            if entry.startswith((".git", "__pycache__", ".venv", "node_modules")):
                continue
            full_path = os.path.join(target_path, entry)
            if os.path.isdir(full_path):
                items.append(f"[DIR]  {entry}/")
            else:
                items.append(f"[FILE] {entry}")

        result_str = (
            f"Workspace Path: '{target_path}' ({len(items)} item(s) found):\n"
            + "\n".join(items)
        )
        log.info("[TOOL RESULT] workspace_discover found %d item(s)", len(items))
        return result_str
    except Exception as e:  # noqa: BLE001
        log.error("[TOOL ERROR] workspace_discover failed: %s", e)
        return f"Error discovering workspace path '{target_path}': {e}"
