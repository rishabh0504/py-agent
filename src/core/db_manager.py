from __future__ import annotations

import os
import platform
import sqlite3
import sys
import uuid
from datetime import datetime

from .env import EnvConfig
from .logger import get_logger

log = get_logger("db_manager")


class WorkspaceDBManager:
    """SQLite Database Manager for persisting workspace metadata and active workspace tracking."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or EnvConfig.get_sqlite_db_path()
        self.active_workspace_path: str | None = None
        self.init_db()

    def set_active_workspace(self, folder_path: str | None):
        """Set or clear the active attached workspace directory path."""
        if folder_path:
            self.active_workspace_path = os.path.abspath(folder_path)
            log.info(
                "[DB WORKSPACE ACTIVE] Set active workspace path: %s",
                self.active_workspace_path,
            )
        else:
            self.active_workspace_path = None
            log.info("[DB WORKSPACE ACTIVE] Cleared active workspace path.")

    def get_active_workspace_path(self) -> str | None:
        """Return the official active attached workspace directory, or None if no workspace is attached."""
        return self.active_workspace_path

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialize database schema tables for workspaces, conversations, and chat messages."""
        log.info("[DB INIT] Connecting to SQLite database at: %s", self.db_path)
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 1. Workspaces Table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS workspaces (
                    id TEXT PRIMARY KEY,
                    folder_path TEXT NOT NULL UNIQUE,
                    folder_name TEXT NOT NULL,
                    os_name TEXT NOT NULL,
                    platform_system TEXT NOT NULL,
                    platform_release TEXT NOT NULL,
                    architecture TEXT NOT NULL,
                    python_version TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_attached_at TEXT NOT NULL
                )
                """
            )

            # 2. Conversations Table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    session_id TEXT PRIMARY KEY,
                    workspace_id TEXT,
                    created_at TEXT NOT NULL,
                    last_active_at TEXT NOT NULL,
                    FOREIGN KEY (workspace_id) REFERENCES workspaces (id) ON DELETE SET NULL
                )
                """
            )

            # 3. Chat Messages Table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES conversations (session_id) ON DELETE CASCADE
                )
                """
            )

            conn.commit()
        log.info("[DB INIT] SQLite database tables verified successfully.")

    def clear_all_data(self):
        """Clean all data records from SQLite tables on application exit or reset."""
        log.info("[DB CLEANUP] Purging all workspace and chat records from SQLite...")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM chat_messages;")
            cursor.execute("DELETE FROM conversations;")
            cursor.execute("DELETE FROM workspaces;")
            conn.commit()
        log.info("[DB CLEANUP SUCCESS] SQLite tables wiped successfully.")

    def cleanup_on_exit(self):
        """Clean up active state and wipe SQLite persistent data when application closes."""
        self.set_active_workspace(None)
        self.clear_all_data()

    def save_workspace(self, folder_path: str) -> dict[str, str]:
        """Record workspace folder metadata and system OS environment into SQLite database."""
        abs_path = os.path.abspath(folder_path)
        folder_name = os.path.basename(abs_path) or abs_path
        now_iso = datetime.now().astimezone().isoformat()

        self.set_active_workspace(abs_path)

        os_name = os.name
        platform_system = platform.system()
        platform_release = platform.release()
        architecture = platform.machine()
        python_ver = sys.version.split()[0]

        log.info(
            "[DB WORKSPACE SAVE] Processing workspace path '%s' (OS: %s %s %s)",
            abs_path,
            platform_system,
            platform_release,
            architecture,
        )

        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Check if workspace already exists
            cursor.execute(
                "SELECT id, created_at FROM workspaces WHERE folder_path = ?",
                (abs_path,),
            )
            row = cursor.fetchone()

            if row:
                workspace_id = row["id"]
                created_at = row["created_at"]
                cursor.execute(
                    """
                    UPDATE workspaces
                    SET folder_name = ?, os_name = ?, platform_system = ?, platform_release = ?,
                        architecture = ?, python_version = ?, last_attached_at = ?
                    WHERE id = ?
                    """,
                    (
                        folder_name,
                        os_name,
                        platform_system,
                        platform_release,
                        architecture,
                        python_ver,
                        now_iso,
                        workspace_id,
                    ),
                )
                log.info(
                    "[DB WORKSPACE UPDATE] Updated workspace record ID: %s",
                    workspace_id,
                )
            else:
                workspace_id = str(uuid.uuid4())
                created_at = now_iso
                cursor.execute(
                    """
                    INSERT INTO workspaces (
                        id, folder_path, folder_name, os_name, platform_system,
                        platform_release, architecture, python_version, created_at, last_attached_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        workspace_id,
                        abs_path,
                        folder_name,
                        os_name,
                        platform_system,
                        platform_release,
                        architecture,
                        python_ver,
                        created_at,
                        now_iso,
                    ),
                )
                log.info(
                    "[DB WORKSPACE INSERT] Created new workspace record ID: %s",
                    workspace_id,
                )

            conn.commit()

        return {
            "id": workspace_id,
            "folder_path": abs_path,
            "folder_name": folder_name,
            "os_name": os_name,
            "platform_system": platform_system,
            "platform_release": platform_release,
            "architecture": architecture,
            "python_version": python_ver,
            "created_at": created_at,
            "last_attached_at": now_iso,
        }

    def get_workspace_context_prompt(self, folder_path: str | None) -> str:
        """Generate formatted workspace metadata prompt context. Returns 'No workspace attached' if None."""
        if not folder_path:
            return (
                "=== ATTACHED WORKSPACE METADATA CONTEXT ===\n"
                "Status: No workspace folder currently attached.\n"
                "Note: Prompt user to click the '+' button above the chat box if they want to attach a folder."
            )

        rec = self.save_workspace(folder_path)
        abs_path = rec["folder_path"]

        top_files = []
        try:
            entries = os.listdir(abs_path)
            for entry in entries[:30]:
                if entry.startswith((".git", "__pycache__", ".venv", "node_modules")):
                    continue
                full_entry_path = os.path.join(abs_path, entry)
                if os.path.isdir(full_entry_path):
                    top_files.append(f"{entry}/")
                else:
                    top_files.append(entry)
        except OSError as e:
            log.warning(
                "[DB WORKSPACE SCAN WARNING] Could not list directory '%s': %s",
                abs_path,
                e,
            )
            top_files = ["(Inaccessible directory)"]

        files_summary = ", ".join(top_files) if top_files else "None or inaccessible"

        context_prompt = (
            "=== ATTACHED WORKSPACE METADATA CONTEXT ===\n"
            f"Workspace Path: {rec['folder_path']}\n"
            f"Folder Name: {rec['folder_name']}\n"
            f"Operating System: {rec['platform_system']} {rec['platform_release']} ({rec['architecture']}, os_name: {rec['os_name']})\n"
            f"Python Runtime: {rec['python_version']}\n"
            f"Workspace Top Files: {files_summary}\n"
            "===========================================\n"
            "Use this exact workspace path and OS metadata when answering user queries about their environment."
        )
        return context_prompt

    def get_workspace(self, workspace_id: str) -> dict[str, str] | None:
        """Fetch workspace record by ID."""
        log.info("[DB FETCH WORKSPACE] Fetching record for ID: %s", workspace_id)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM workspaces WHERE id = ?", (workspace_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_schema_info(self) -> str:
        """Reflect database schema tables and column definitions formatted for AI tool consumption."""
        log.info("[DB SCHEMA REFLECT] Fetching sqlite_master DDL statements.")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
            )
            tables = cursor.fetchall()

            schema_parts = ["=== SQLite Database Schema ==="]
            for table in tables:
                schema_parts.append(f"\nTable: {table['name']}\nSQL: {table['sql']}")

            return "\n".join(schema_parts)

    def execute_query(self, sql_query: str) -> list[dict]:
        """Execute a SELECT query against the SQLite workspace database safely."""
        cleaned_sql = sql_query.strip()
        log.info("[DB QUERY EXECUTE] Executing SQL: %s", cleaned_sql)
        if not cleaned_sql.upper().startswith(("SELECT", "PRAGMA", "EXPLAIN")):
            log.warning(
                "[DB QUERY REJECTED] Non-read-only query blocked: %s", cleaned_sql
            )
            raise ValueError(
                "Only read-only SELECT queries are allowed via this tool interface."
            )

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(cleaned_sql)
            rows = cursor.fetchall()
            log.info("[DB QUERY SUCCESS] Returned %d row(s).", len(rows))
            return [dict(r) for r in rows]


# Singleton database manager instance
db_manager = WorkspaceDBManager()
