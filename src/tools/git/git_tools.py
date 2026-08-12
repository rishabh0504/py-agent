from __future__ import annotations

# pyrefly: ignore [missing-import]
from langchain.tools import tool

from ...core.logger import get_logger

log = get_logger("tools.git")


@tool
def git_tool_command_generation(user_query: str) -> str:
    """Generate recommended git command strings for a given user query.

    Args:
        user_query: User query text describing desired git operation.
    """
    log.info(
        "[TOOL CALL] Executing git_tool_command_generation: query='%s'", user_query
    )
    q = user_query.lower()
    if "status" in q:
        cmd = "git status"
    elif "commit" in q:
        cmd = "git commit -m 'Your commit message'"
    elif "branch" in q:
        cmd = "git branch -a"
    elif "log" in q:
        cmd = "git log --oneline -n 10"
    elif "push" in q:
        cmd = "git push origin main"
    elif "pull" in q:
        cmd = "git pull"
    else:
        cmd = f"git status # Command generated for: {user_query}"

    log.info("[TOOL RESULT] Generated git command: %s", cmd)
    return cmd
