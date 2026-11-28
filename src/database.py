
import sqlite3
import json
from datetime import datetime, timezone

from config import DATABASE_PATH


def initialize_database():
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS market_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                buy_price REAL,
                sell_price REAL,
                orders INTEGER,
                recorded_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_item_time
            ON market_history(item, recorded_at)
        """)


def save_market_data(df):
    timestamp = datetime.now(timezone.utc).isoformat()

    records = []

    for _, row in df.iterrows():
        records.append((
            str(row["item"]),
            row.get("buy_price"),
            row.get("sell_price"),
            row.get("orders", 0),
            timestamp
        ))

    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.executemany("""
            INSERT INTO market_history
            (item, buy_price, sell_price, orders, recorded_at)
            VALUES (?, ?, ?, ?, ?)
        """, records)


def get_history(item, limit=100):
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.execute("""
            SELECT buy_price, sell_price, orders, recorded_at
            FROM market_history
            WHERE item = ?
            ORDER BY recorded_at DESC
            LIMIT ?
        """, (item, limit))

        return cursor.fetchall()
