"""
SQLite database initialization and helper functions.
"""

import sqlite3
import os
from datetime import datetime, timezone
from config import DB_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS uploads (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            type        TEXT    NOT NULL,
            content_path TEXT,
            text_content TEXT,
            upload_time TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS moderation_results (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            upload_id    INTEGER NOT NULL,
            rule_flag    INTEGER NOT NULL DEFAULT 0,
            ai_flag      INTEGER NOT NULL DEFAULT 0,
            final_status TEXT    NOT NULL,
            confidence   REAL    NOT NULL DEFAULT 0.0,
            created_at   TEXT    NOT NULL,
            FOREIGN KEY (upload_id) REFERENCES uploads(id)
        );

        CREATE TABLE IF NOT EXISTS stage_logs (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            upload_id INTEGER NOT NULL,
            stage     TEXT    NOT NULL,
            decision  TEXT,
            details   TEXT,
            timestamp TEXT    NOT NULL,
            FOREIGN KEY (upload_id) REFERENCES uploads(id)
        );

        CREATE TABLE IF NOT EXISTS moderation_terms (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            term     TEXT    NOT NULL,
            category TEXT    NOT NULL,
            severity TEXT    NOT NULL,
            language TEXT    DEFAULT 'en',
            active   INTEGER DEFAULT 1
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS moderation_terms_fts 
        USING fts5(term, category, content='moderation_terms', content_rowid='id');

        -- FTS5 Sync Triggers
        CREATE TRIGGER IF NOT EXISTS moderation_terms_ai AFTER INSERT ON moderation_terms 
        BEGIN
            INSERT INTO moderation_terms_fts(rowid, term, category) VALUES (new.id, new.term, new.category);
        END;

        CREATE TRIGGER IF NOT EXISTS moderation_terms_ad AFTER DELETE ON moderation_terms 
        BEGIN
            INSERT INTO moderation_terms_fts(moderation_terms_fts, rowid, term, category) VALUES('delete', old.id, old.term, old.category);
        END;

        CREATE TRIGGER IF NOT EXISTS moderation_terms_au AFTER UPDATE ON moderation_terms 
        BEGIN
            INSERT INTO moderation_terms_fts(moderation_terms_fts, rowid, term, category) VALUES('delete', old.id, old.term, old.category);
            INSERT INTO moderation_terms_fts(rowid, term, category) VALUES (new.id, new.term, new.category);
        END;
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Initialized database at: {DB_PATH}")


def insert_upload(
    upload_type: str,
    content_path: str = None,
    text_content: str = None,
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO uploads (type, content_path, text_content, upload_time)
        VALUES (?, ?, ?, ?)
        """,
        (upload_type, content_path, text_content, _now()),
    )
    upload_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return upload_id


def insert_moderation_result(
    upload_id: int,
    rule_flag: bool,
    ai_flag: bool,
    final_status: str,
    confidence: float,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO moderation_results
            (upload_id, rule_flag, ai_flag, final_status, confidence, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (upload_id, int(rule_flag), int(ai_flag), final_status, confidence, _now()),
    )
    conn.commit()
    conn.close()


def insert_stage_log(
    upload_id: int,
    stage: str,
    decision: str,
    details: str,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO stage_logs (upload_id, stage, decision, details, timestamp)
        VALUES (?, ?, ?, ?, ?)
        """,
        (upload_id, stage, decision, details, _now()),
    )
    conn.commit()
    conn.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


if __name__ == "__main__":
    init_db()
