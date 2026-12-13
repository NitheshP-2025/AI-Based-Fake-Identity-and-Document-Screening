"""SQLite persistence for screening results."""
import json
import sqlite3
from datetime import datetime

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS screenings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    document_name TEXT NOT NULL,
    risk_score REAL NOT NULL,
    verdict TEXT NOT NULL,
    report_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    screening_id INTEGER NOT NULL REFERENCES screenings(id) ON DELETE CASCADE,
    module TEXT NOT NULL,
    name TEXT NOT NULL,
    passed INTEGER NOT NULL,
    severity TEXT,
    detail TEXT
);
CREATE INDEX IF NOT EXISTS idx_findings_screening ON findings(screening_id);
"""


def get_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def save_report(report: dict) -> int:
    init_db()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO screenings (created_at, document_name, risk_score, verdict, report_json) VALUES (?,?,?,?,?)",
            (datetime.utcnow().isoformat(), report["document"], report["risk"]["risk_score"],
             report["risk"]["verdict"], json.dumps(report, default=str)),
        )
        sid = cur.lastrowid
        for module in report["modules"].values():
            for f in module["findings"]:
                conn.execute(
                    "INSERT INTO findings (screening_id, module, name, passed, severity, detail) VALUES (?,?,?,?,?,?)",
                    (sid, f["module"], f["name"], int(f["passed"]), f["severity"], f["detail"]),
                )
        return sid


def list_screenings(limit: int = 50):
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, created_at, document_name, risk_score, verdict FROM screenings ORDER BY id DESC LIMIT ?",
            (limit,)).fetchall()
    return [dict(r) for r in rows]


def get_screening(screening_id: int):
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT report_json FROM screenings WHERE id = ?", (screening_id,)).fetchone()
    return json.loads(row["report_json"]) if row else None
