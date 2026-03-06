"""
storage/database.py
SQLite layer: schema creation, insert, query, delta calculation
"""

import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional
from config import DB_PATH


def _get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if not exist."""
    conn = _get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS bank_rates (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            date          TEXT NOT NULL,
            bank          TEXT NOT NULL,
            term          TEXT NOT NULL,
            rate_online   REAL,
            rate_counter  REAL,
            UNIQUE(date, bank, term)
        );

        CREATE TABLE IF NOT EXISTS ai_articles (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            date       TEXT NOT NULL,
            title      TEXT NOT NULL,
            source     TEXT,
            category   TEXT,
            url        TEXT UNIQUE,
            summary    TEXT,
            published  TEXT
        );

        CREATE TABLE IF NOT EXISTS ai_model_updates (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            date      TEXT NOT NULL,
            model     TEXT NOT NULL,
            title     TEXT NOT NULL,
            url       TEXT UNIQUE,
            published TEXT
        );

        CREATE TABLE IF NOT EXISTS sbv_rates (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            date              TEXT UNIQUE NOT NULL,
            refinancing_rate  REAL,
            rediscount_rate   REAL,
            note              TEXT
        );
    """)
    conn.commit()
    conn.close()


# ── Bank Rates ────────────────────────────────────────────────

def save_bank_rates(rates: list[dict], date: str = None):
    """
    rates: [{"bank": str, "term": str, "rate_online": float, "rate_counter": float}]
    """
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = _get_conn()
    conn.executemany(
        """INSERT OR REPLACE INTO bank_rates (date, bank, term, rate_online, rate_counter)
           VALUES (:date, :bank, :term, :rate_online, :rate_counter)""",
        [{"date": date, **r} for r in rates],
    )
    conn.commit()
    conn.close()


def get_bank_rates_with_delta(date: str = None) -> list[dict]:
    """
    Returns today's rates with delta vs yesterday.
    delta_online: +/- percentage points compared to yesterday
    """
    date = date or datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.strptime(date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")

    conn = _get_conn()
    today_rows = conn.execute(
        "SELECT * FROM bank_rates WHERE date = ?", (date,)
    ).fetchall()
    yesterday_rows = conn.execute(
        "SELECT * FROM bank_rates WHERE date = ?", (yesterday,)
    ).fetchall()
    conn.close()

    # Build a lookup for yesterday
    prev = {(r["bank"], r["term"]): r for r in yesterday_rows}

    result = []
    for row in today_rows:
        key = (row["bank"], row["term"])
        p = prev.get(key)
        delta_online = None
        delta_counter = None
        if p:
            if row["rate_online"] is not None and p["rate_online"] is not None:
                delta_online = round(row["rate_online"] - p["rate_online"], 2)
            if row["rate_counter"] is not None and p["rate_counter"] is not None:
                delta_counter = round(row["rate_counter"] - p["rate_counter"], 2)
        result.append({
            "bank": row["bank"],
            "term": row["term"],
            "rate_online": row["rate_online"],
            "rate_counter": row["rate_counter"],
            "delta_online": delta_online,
            "delta_counter": delta_counter,
        })
    return result


# ── AI Articles ───────────────────────────────────────────────

def get_recent_urls(days: int) -> set:
    """Return set of URLs saved in the last N days (for dedup)."""
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    conn = _get_conn()
    rows = conn.execute(
        "SELECT url FROM ai_articles WHERE date >= ?", (since,)
    ).fetchall()
    conn.close()
    return {r["url"] for r in rows if r["url"]}


def save_articles(articles: list[dict], date: str = None):
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = _get_conn()
    conn.executemany(
        """INSERT OR IGNORE INTO ai_articles (date, title, source, category, url, summary, published)
           VALUES (:date, :title, :source, :category, :url, :summary, :published)""",
        [{"date": date, **a} for a in articles],
    )
    conn.commit()
    conn.close()


# ── AI Model Updates ──────────────────────────────────────────

def save_model_updates(updates: list[dict], date: str = None):
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = _get_conn()
    conn.executemany(
        """INSERT OR IGNORE INTO ai_model_updates (date, model, title, url, published)
           VALUES (:date, :model, :title, :url, :published)""",
        [{"date": date, **u} for u in updates],
    )
    conn.commit()
    conn.close()


# ── SBV Rate ──────────────────────────────────────────────────

def save_sbv_rate(data: dict, date: str = None):
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = _get_conn()
    conn.execute(
        """INSERT OR REPLACE INTO sbv_rates (date, refinancing_rate, rediscount_rate, note)
           VALUES (?, ?, ?, ?)""",
        (date, data.get("refinancing_rate"), data.get("rediscount_rate"), data.get("note")),
    )
    conn.commit()
    conn.close()


def get_sbv_rate(date: str = None) -> Optional[dict]:
    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = _get_conn()
    row = conn.execute(
        "SELECT * FROM sbv_rates WHERE date = ?", (date,)
    ).fetchone()
    # Fallback: get the latest available
    if not row:
        row = conn.execute(
            "SELECT * FROM sbv_rates ORDER BY date DESC LIMIT 1"
        ).fetchone()
    conn.close()
    return dict(row) if row else None
