"""Report the three current destinations, for a look over SSH without going to the screen.

    python -m traveldreamer.now

Shows the most recent pick up to today with each destination's latest stored price. The database is opened
read-only, so this is safe to run while the hourly tick is working.
"""
from __future__ import annotations

import argparse
import sqlite3
from datetime import date
from pathlib import Path

from . import store
from .clock import SystemClock
from .config import load_config


def report(conn, today: date, origin: tuple) -> str:
    day = store.latest_pick_day(conn, today)
    if day is None:
        return "No destinations have been picked yet."
    when = "today" if day == today else f"{(today - day).days} days old"
    out = [f"Picked {day:%a %b %-d, %Y} ({when})"]
    for slot, code in enumerate(store.pick_codes(conn, day), 1):
        d = store.latest_fare(conn, code, origin)
        out.append(f"  {slot}. {d.name}, {d.country} ({d.code})  ${d.price:,}" if d else f"  {slot}. {code}")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--db", help="database path (default: from config.toml)")
    a = ap.parse_args()
    cfg = load_config()
    path = Path(a.db or cfg["storage"]["db_path"])
    if not path.exists():
        raise SystemExit(f"No database at {path}. Run this from the software/ folder.")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    today = SystemClock(cfg["schedule"]["timezone"]).now().date()
    print(report(conn, today, (cfg["origin"]["lat"], cfg["origin"]["lon"])))


if __name__ == "__main__":
    main()
