"""
run_once.py
One scan cycle, then exit - used by GitHub Actions (runs every 5 minutes).
Scans the watchlist, sends any qualifying signals, resolves finished trades,
and writes a readable accuracy report to stats.txt.
"""

import asyncio
import logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

import tracker
import check_outcomes
import stats
import main as bot


async def run():
    tracker.init_db()
    await bot.scan_all()
    check_outcomes.run_check()
    with open("stats.txt", "w") as f:
        f.write(stats.build_report() + "\n")


if __name__ == "__main__":
    asyncio.run(run())
