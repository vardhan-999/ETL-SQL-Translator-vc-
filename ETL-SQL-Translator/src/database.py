from pathlib import Path
import sqlite3
from typing import Dict, Any, List
import json

DB_PATH = Path("migration_history.db")


def init_db(db_path: Path = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS migrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT,
            source_dialect TEXT,
            target_dialect TEXT,
            status TEXT,
            timestamp TEXT,
            issues_found TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def insert_record(record: Dict[str, Any], db_path: Path = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute(
        "INSERT INTO migrations (file_name, source_dialect, target_dialect, status, timestamp, issues_found) VALUES (?, ?, ?, ?, ?, ?)",
        (
            record.get("file_name"),
            record.get("source_dialect"),
            record.get("target_dialect"),
            record.get("status"),
            record.get("timestamp"),
            json.dumps(record.get("issues_found") or []),
        ),
    )
    conn.commit()
    conn.close()


def fetch_all(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT file_name, source_dialect, target_dialect, status, timestamp, issues_found FROM migrations ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    results = []
    for r in rows:
        results.append(
            {
                "file_name": r[0],
                "source_dialect": r[1],
                "target_dialect": r[2],
                "status": r[3],
                "timestamp": r[4],
                "issues_found": json.loads(r[5] or "[]"),
            }
        )
    return results
