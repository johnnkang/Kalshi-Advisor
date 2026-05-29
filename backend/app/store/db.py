"""SQLite persistence for snapshots, analyses, recommendations, and settled outcomes.

Uses the stdlib sqlite3 module (no ORM) to keep dependencies light. The DB is a local file;
its only job is to let the Track Record section evaluate how past picks actually turned out.
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from typing import Any, Optional

_SCHEMA = """
CREATE TABLE IF NOT EXISTS recommendations (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id        TEXT NOT NULL,
    created_at    REAL NOT NULL,
    ticker        TEXT NOT NULL,
    title         TEXT,
    category      TEXT,
    side          TEXT,              -- YES / NO / PASS
    entry_price   REAL,
    implied_prob  REAL,
    fair_prob     REAL,
    edge          REAL,
    expected_value REAL,
    reward_risk   REAL,
    suggested_fraction REAL,
    confidence    REAL,
    composite_score REAL,
    summary       TEXT,
    analysis_json TEXT,              -- full AI analysis blob
    close_time    TEXT
);
CREATE INDEX IF NOT EXISTS idx_rec_run ON recommendations(run_id);
CREATE INDEX IF NOT EXISTS idx_rec_ticker ON recommendations(ticker);

CREATE TABLE IF NOT EXISTS outcomes (
    ticker      TEXT PRIMARY KEY,
    result      TEXT,                -- yes / no
    settled_at  REAL
);

CREATE TABLE IF NOT EXISTS runs (
    run_id      TEXT PRIMARY KEY,
    created_at  REAL,
    market_count INTEGER,
    analyzed_count INTEGER,
    ai_enabled  INTEGER
);
"""


class Store:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        parent = os.path.dirname(db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # --- writes ---
    def record_run(self, run_id: str, market_count: int, analyzed_count: int, ai_enabled: bool) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO runs(run_id, created_at, market_count, analyzed_count, ai_enabled)"
                " VALUES (?,?,?,?,?)",
                (run_id, time.time(), market_count, analyzed_count, int(ai_enabled)),
            )
            self._conn.commit()

    def save_recommendations(self, run_id: str, recs: list[dict[str, Any]]) -> None:
        now = time.time()
        rows = [
            (
                run_id, now, r.get("ticker"), r.get("title"), r.get("category"),
                r.get("side"), r.get("entry_price"), r.get("implied_prob"),
                r.get("fair_prob"), r.get("edge"), r.get("expected_value"),
                r.get("reward_risk"), r.get("suggested_fraction"), r.get("confidence"),
                r.get("composite_score"), r.get("summary"),
                json.dumps(r.get("analysis")) if r.get("analysis") is not None else None,
                r.get("close_time"),
            )
            for r in recs
        ]
        with self._lock:
            self._conn.executemany(
                """INSERT INTO recommendations
                   (run_id, created_at, ticker, title, category, side, entry_price,
                    implied_prob, fair_prob, edge, expected_value, reward_risk,
                    suggested_fraction, confidence, composite_score, summary,
                    analysis_json, close_time)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                rows,
            )
            self._conn.commit()

    def upsert_outcome(self, ticker: str, result: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO outcomes(ticker, result, settled_at) VALUES (?,?,?)",
                (ticker, result, time.time()),
            )
            self._conn.commit()

    # --- reads ---
    def distinct_recommended_tickers(self) -> list[str]:
        cur = self._conn.execute(
            "SELECT DISTINCT ticker FROM recommendations WHERE side IN ('YES','NO')"
        )
        return [row["ticker"] for row in cur.fetchall()]

    def settled_tickers(self) -> set[str]:
        cur = self._conn.execute("SELECT ticker FROM outcomes")
        return {row["ticker"] for row in cur.fetchall()}

    def graded_recommendations(self) -> list[dict[str, Any]]:
        """Recommendations joined with outcomes (only those that have settled)."""
        cur = self._conn.execute(
            """SELECT r.*, o.result AS outcome
               FROM recommendations r
               JOIN outcomes o ON o.ticker = r.ticker
               WHERE r.side IN ('YES','NO')
               ORDER BY r.created_at DESC"""
        )
        return [dict(row) for row in cur.fetchall()]

    def latest_run_id(self) -> Optional[str]:
        cur = self._conn.execute("SELECT run_id FROM runs ORDER BY created_at DESC LIMIT 1")
        row = cur.fetchone()
        return row["run_id"] if row else None
