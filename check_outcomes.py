"""
check_outcomes.py
Resolves PENDING signals as WIN / LOSS / FLAT the way the trade is really placed:
  entry  = price at (signal time + ENTRY_DELAY_MINUTES)   <- the entry time in the Telegram message
  exit   = price at (entry + suggested duration)
CALL wins if exit > entry, PUT wins if exit < entry, equal = FLAT (stake returned).
"""

import sqlite3
import logging
from datetime import datetime, timedelta, timezone

import data_fetch
import tracker

log = logging.getLogger(__name__)

ENTRY_DELAY_MINUTES = 2   # must match the entry delay in telegram_bot.py
EXPIRE_AFTER_HOURS = 48   # 1-minute history only goes back a few days


def _price_at(df, when):
    """Open of the first 1-minute candle at/after `when`, or None if not available yet."""
    later = df[df.index >= when]
    if later.empty:
        return None
    return float(later["open"].iloc[0])


def run_check():
    tracker.init_db()
    conn = sqlite3.connect(tracker.DB_PATH)
    pending = conn.execute(
        "SELECT id, ticker, direction, timestamp, duration_minutes FROM signals WHERE outcome='PENDING'"
    ).fetchall()
    conn.close()

    if not pending:
        log.info("No pending signals.")
        return

    now = datetime.now(timezone.utc)
    cache = {}

    for sid, ticker, direction, ts, duration in pending:
        try:
            sent = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)
            entry_at = sent + timedelta(minutes=ENTRY_DELAY_MINUTES)
            exit_at = entry_at + timedelta(minutes=duration or 2)

            if now < exit_at + timedelta(minutes=2):
                continue  # trade hasn't finished yet

            if now - sent > timedelta(hours=EXPIRE_AFTER_HOURS):
                tracker.update_outcome(sid, "EXPIRED", None)
                continue

            if ticker not in cache:
                cache[ticker] = data_fetch.get_intraday_history(ticker, period="5d", interval="1m")
            df = cache[ticker]

            entry_price = _price_at(df, entry_at)
            exit_price = _price_at(df, exit_at)
            if entry_price is None or exit_price is None:
                continue  # data not available yet, retry next run

            if exit_price == entry_price:
                outcome = "FLAT"
            elif (exit_price > entry_price) == (direction == "CALL"):
                outcome = "WIN"
            else:
                outcome = "LOSS"

            tracker.update_outcome(sid, outcome, exit_price)
            log.info(f"#{sid} {ticker} {direction}: {entry_price} -> {exit_price} = {outcome}")
        except Exception as e:
            log.error(f"#{sid} {ticker}: could not resolve - {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    run_check()
