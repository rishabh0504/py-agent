from __future__ import annotations

import json

# pyrefly: ignore [missing-import]
from langchain_core.tools import tool

from ...core.db_manager import db_manager
from ...core.logger import get_logger

log = get_logger("tools.db")


@tool
def get_db_schema() -> str:
    """Return the complete SQLite database schema, table structures, and column definitions.

    Use this tool to understand table layouts (workspaces, conversations, chat_messages)
    before running SQL queries.
    """
    log.info("[TOOL CALL] Executing tool: get_db_schema")
    try:
        schema = db_manager.get_schema_info()
        log.info("[TOOL RESULT] Returned schema (%d chars)", len(schema))
        return schema
    except Exception as e:  # noqa: BLE001
        log.error("[TOOL ERROR] get_db_schema failed: %s", e)
        return f"Error fetching schema: {e}"


@tool
def query_workspace_db(sql_query: str) -> str:
    """Execute a read-only SQL SELECT query against the local workspace database.

    Args:
        sql_query: SQL SELECT query to execute (e.g., "SELECT * FROM workspaces;")
    """
    log.info("[TOOL CALL] Executing tool: query_workspace_db with sql: '%s'", sql_query)
    try:
        results = db_manager.execute_query(sql_query)
        res_str = json.dumps(results, indent=2) if results else "0 rows returned."
        log.info("[TOOL RESULT] Returned %d row(s)", len(results))
        return res_str
    except Exception as e:  # noqa: BLE001
        log.error("[TOOL ERROR] query_workspace_db failed: %s", e)
        return f"Error executing SQL query: {e}"
