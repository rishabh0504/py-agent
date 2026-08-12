from __future__ import annotations

from pydantic import BaseModel


class TerminalResult(BaseModel):
    success: bool
    exit_code: int | None
    stdout: str
    stderr: str
    command: str
    cwd: str
    timed_out: bool
