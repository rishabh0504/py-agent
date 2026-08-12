from __future__ import annotations

import subprocess

# pyrefly: ignore [missing-import]
from langchain.tools import tool

from ...core.db_manager import db_manager
from ...core.logger import get_logger

log = get_logger("tools.terminal")


@tool
def terminal_executor(
    command: str,
    workspace_path: str | None = None,
) -> str:
    """Execute a terminal shell command in the active attached workspace directory.

    Use this for operations like: git commands, package managers, test runners, linters, filesystem commands.

    Args:
        command: Complete shell command string to execute (e.g., 'ls -la', 'git status', 'python --version').
        workspace_path: Optional working directory override.
    """
    active_path = db_manager.get_active_workspace_path()

    if not active_path and (not workspace_path or workspace_path == "."):
        log.info(
            "[TOOL CALL REJECTED] terminal_executor called with no attached workspace."
        )
        return (
            "No workspace folder is currently attached to this chat session. "
            "Please instruct the user to attach a workspace folder using the '+' icon above the chat box."
        )

    effective_cwd = (
        workspace_path if (workspace_path and workspace_path != ".") else active_path
    )

    log.info(
        "[TOOL CALL] Executing terminal_executor: command='%s', cwd='%s'",
        command,
        effective_cwd,
    )
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=effective_cwd,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        output = result.stdout.strip()
        if result.stderr.strip():
            output += f"\n[STDERR]\n{result.stderr.strip()}"

        if not output:
            output = (
                f"Command '{command}' completed with exit code {result.returncode}."
            )

        log.info(
            "[TOOL RESULT] Command completed (exit_code=%d, output_len=%d)",
            result.returncode,
            len(output),
        )
        return output
    except Exception as e:  # noqa: BLE001
        log.error("[TOOL ERROR] terminal_executor failed: %s", e)
        return f"Error executing command '{command}': {e}"
