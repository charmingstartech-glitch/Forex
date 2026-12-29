"""
tracker.py
Logs every signal sent so REAL accuracy can be measured over time.
Outcomes are scored the way the trade is actually placed: entry price at the
suggested entry time, exit price after the suggested duration.
"""

import sqlite3
from datetime import datetime

DB_PATH = "signals.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT,
            direction TEXT,
            score INTEGER,
            price_at_signal REAL,
            contract_symbol TEXT,
            strike REAL,
            timestamp TEXT,
            outcome TEXT DEFAULT 'PENDING',
            price_after REAL,
            checked_at TEXT,
            duration_minutes INTEGER
        )
    """)
    cols = [r[1] for r in conn.execute("PRAGMA table_info(signals)").fetchall()]
    if "duration_minutes" not in cols:
        conn.execute("ALTER TABLE signals ADD COLUMN duration_minutes INTEGER")
    conn.commit()
    conn.close()


def log_signal(ticker, direction, score, price_at_signal, contract=None, duration_minutes=None):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """INSERT INTO signals
           (ticker, direction, score, price_at_signal, contract_symbol, strike, timestamp, duration_minutes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            ticker, direction, score, price_at_signal,
            contract.get("contractSymbol") if contract else None,
            contract.get("strike") if contract else None,
            datetime.utcnow().isoformat(),
            duration_minutes,
        ),
    )
    conn.commit()
    conn.close()


def update_outcome(signal_id, outcome, price_after):
    """outcome: 'WIN', 'LOSS', 'FLAT' (pushed), or 'EXPIRED' (no data to score it)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "UPDATE signals SET outcome=?, price_after=?, checked_at=? WHERE id=?",
        (outcome, price_after, datetime.utcnow().isoformat(), signal_id),
    )
    conn.commit()
    conn.close()


def minutes_since_last_signal(ticker):
    """Minutes since the last signal for this ticker, or None if none yet."""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT timestamp FROM signals WHERE ticker=? ORDER BY id DESC LIMIT 1", (ticker,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    return (datetime.utcnow() - datetime.fromisoformat(row[0])).total_seconds() / 60


def get_accuracy_stats():
    """Real win rate = wins / (wins + losses). Pushes (FLAT) and expired are excluded."""
    conn = sqlite3.connect(DB_PATH)
    counts = dict(conn.execute("SELECT outcome, COUNT(*) FROM signals GROUP BY outcome").fetchall())
    conn.close()
    wins, losses = counts.get("WIN", 0), counts.get("LOSS", 0)
    total = wins + losses
    return {
        "total_resolved": total,
        "wins": wins,
        "losses": losses,
        "flat": counts.get("FLAT", 0),
        "accuracy_pct": round(wins / total * 100, 1) if total else 0,
    }


if __name__ == "__main__":
    init_db()
    print(get_accuracy_stats())
