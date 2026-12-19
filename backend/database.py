import sqlite3
import json
from typing import List, Dict
from pathlib import Path

DB_PATH = Path(__file__).parent / "shieldllm_audit.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                allowed INTEGER NOT NULL,
                risk_score REAL NOT NULL,
                stage_triggered TEXT NOT NULL,
                threats TEXT NOT NULL,
                latency_ms REAL NOT NULL,
                snippet TEXT NOT NULL
            )
        """)
        conn.commit()


def insert_log(entry: Dict):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO audit_logs
            (timestamp, provider, model, allowed, risk_score, stage_triggered, threats, latency_ms, snippet)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry["timestamp"],
                entry["provider"],
                entry["model"],
                1 if entry["allowed"] else 0,
                entry["risk_score"],
                entry["stage_triggered"],
                json.dumps(entry["threats"]),
                entry["latency_ms"],
                entry["snippet"],
            ),
        )
        conn.commit()


def fetch_logs(limit: int = 50) -> List[Dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [
        {
            "id": r["id"],
            "timestamp": r["timestamp"],
            "provider": r["provider"],
            "model": r["model"],
            "allowed": bool(r["allowed"]),
            "risk_score": r["risk_score"],
            "stage_triggered": r["stage_triggered"],
            "threats": json.loads(r["threats"]),
            "latency_ms": r["latency_ms"],
            "snippet": r["snippet"],
        }
        for r in rows
    ]
