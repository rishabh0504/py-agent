from typing import Literal

from langchain.tools import tool


@tool
def terminal_executor(
    command: str,
    shell: Literal["bash", "zsh", "sh"] = "bash",
    cwd: str = ".",
    timeout: int = 120,
    max_output: int = 50_000,
) -> str:
    """
    Execute a terminal command in the current workspace.

    Use this for any terminal operation such as:
    - Git commands
    - package managers
    - test runners
    - build commands
    - linters
    - formatters
    - Python/Node/Go/Rust commands
    - Docker commands
    - filesystem commands
    - shell pipelines and scripts

    The command is executed from `cwd`.

    Args:
        command: Complete shell command to execute.
        shell: Shell used to execute the command.
        cwd: Working directory for the command.
        timeout: Maximum execution time in seconds.
        max_output: Maximum stdout/stderr characters returned.
    """
    # implementation
    return ""
