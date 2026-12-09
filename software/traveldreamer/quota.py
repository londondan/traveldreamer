"""SerpApi quota counter (A5, V1 R3): warn at 70%, block at 225 of 250 per calendar month.

The stop cannot be loosened by a typo in config.toml: whatever the file says, the effective stop is never
above HARD_CEILING, and a value that is not a sensible whole number is ignored with an error in the log.
Config can only make the stop stricter.
"""
from __future__ import annotations

import logging
import sqlite3
from datetime import datetime

log = logging.getLogger(__name__)


HARD_CEILING = 225                 # calls per month, whatever config.toml says (plan: 250)
DEFAULT_ALERT_FRACTIONS = (0.70, 0.90)


class QuotaExceeded(RuntimeError):
    pass


def _whole(value, default: int, what: str) -> int:
    if isinstance(value, int) and not isinstance(value, bool) and value > 0:
        return value
    log.error("config quota.%s = %r is not a positive whole number; using %d", what, value, default)
    return default


class QuotaCounter:
    def __init__(self, conn: sqlite3.Connection, hard_stop: int = 225,
                 monthly_limit: int = 250, warn_fraction: float = 0.70):
        self.conn = conn
        self.limit = _whole(monthly_limit, 250, "monthly_limit")
        stop = _whole(hard_stop, HARD_CEILING, "hard_stop")
        if stop > HARD_CEILING:
            log.error("config quota.hard_stop = %d is above the safe ceiling; using %d", stop, HARD_CEILING)
        self.hard_stop = min(stop, HARD_CEILING, self.limit)
        if not isinstance(warn_fraction, (int, float)) or not 0 < warn_fraction <= 1:
            log.error("config quota.warn_fraction = %r is not between 0 and 1; using 0.70", warn_fraction)
            warn_fraction = 0.70
        self.warn_at = int(self.limit * warn_fraction)

    @classmethod
    def from_cfg(cls, conn, q: dict) -> "QuotaCounter":
        return cls(conn, q.get("hard_stop", HARD_CEILING), q.get("monthly_limit", 250), q.get("warn_fraction", 0.70))

    @staticmethod
    def _month(now: datetime) -> str:
        return now.strftime("%Y-%m")

    def used(self, now: datetime) -> int:
        row = self.conn.execute("SELECT COUNT(*) FROM api_usage WHERE month=?",
                                (self._month(now),)).fetchone()
        return row[0]

    def check(self, now: datetime) -> None:
        if self.used(now) >= self.hard_stop:
            raise QuotaExceeded(f"{self.used(now)} calls used this month (hard stop {self.hard_stop})")

    def record(self, now: datetime, endpoint: str, ok: bool = True) -> int:
        self.conn.execute("INSERT INTO api_usage(month, at, endpoint, ok) VALUES (?,?,?,?)",
                          (self._month(now), now.isoformat(), endpoint, int(ok)))
        self.conn.commit()
        n = self.used(now)
        if n >= self.warn_at:
            log.warning("SerpApi quota at %d of %d this month", n, self.limit)
        return n


def by_month(conn: sqlite3.Connection) -> list:
    """[(month, calls, failed calls, region fetches, insight searches)], newest month first."""
    return conn.execute(
        "SELECT month, COUNT(*), SUM(ok=0), SUM(endpoint LIKE 'explore:%'), SUM(endpoint LIKE 'insight:%')"
        " FROM api_usage GROUP BY month ORDER BY month DESC").fetchall()


def report(conn: sqlite3.Connection, now: datetime, q: dict | None = None) -> str:
    """The monthly report: calls used per month with a projection for the current one."""
    counter = QuotaCounter.from_cfg(conn, q or {})
    lines = [f"SerpApi searches (plan {counter.limit} a month, we stop at {counter.hard_stop})", ""]
    rows = by_month(conn)
    if not rows:
        return lines[0] + "\n\nNo searches recorded yet."
    lines.append(f"{'month':8} {'used':>5} {'of stop':>8} {'regions':>8} {'insights':>9} {'failed':>7}")
    for month, used, failed, regions, ins in rows:
        lines.append(f"{month:8} {used:5d} {100 * used // counter.hard_stop:7d}% {regions or 0:8d} {ins or 0:9d} {failed or 0:7d}")
    cur = counter._month(now)
    used = counter.used(now)
    first = conn.execute("SELECT MIN(at) FROM api_usage WHERE month=?", (cur,)).fetchone()[0]
    if used and first:
        days_in = max(1, now.day)
        days_total = (datetime(now.year + (now.month == 12), now.month % 12 + 1, 1) - datetime(now.year, now.month, 1)).days
        lines += ["", f"This month: {used} used, about {round(used / days_in * days_total)} by month end at this pace."]
    return "\n".join(lines)


def alert_levels(conn, notifier, now: datetime, q: dict) -> list:
    """R3: one push notice when the month first reaches each alert fraction (70% and 90%) and when calls stop."""
    from .alerts import send_once
    if notifier is None:
        return []
    counter = QuotaCounter.from_cfg(conn, q)
    used, month, sent = counter.used(now), counter._month(now), []
    for frac in sorted(q.get("alert_fractions", DEFAULT_ALERT_FRACTIONS)):
        if used >= int(counter.limit * frac) and send_once(
                conn, notifier, f"quota:{frac}:{month}", now, "Travel Dreamer: search quota",
                f"{used} of {counter.limit} SerpApi searches used this month ({int(frac * 100)}% reached)."):
            sent.append(frac)
    if used >= counter.hard_stop and send_once(
            conn, notifier, f"quota:stop:{month}", now, "Travel Dreamer: fetching stopped for the month",
            f"{used} searches used; new fare fetches are paused until next month. The frame keeps its last prices.",
            "high"):
        sent.append("stop")
    return sent


def main() -> None:
    from .config import load_config
    from .db import connect
    from .clock import SystemClock
    cfg = load_config()
    print(report(connect(cfg["storage"]["db_path"]), SystemClock(cfg["schedule"]["timezone"]).now(), cfg["quota"]))


if __name__ == "__main__":
    main()
