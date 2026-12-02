"""SerpApi quota counter (A5): warn at 70%, block at 225 of 250 per calendar month."""
from __future__ import annotations

import logging
import sqlite3
from datetime import datetime

log = logging.getLogger(__name__)


class QuotaExceeded(RuntimeError):
    pass


class QuotaCounter:
    def __init__(self, conn: sqlite3.Connection, hard_stop: int = 225,
                 monthly_limit: int = 250, warn_fraction: float = 0.70):
        self.conn, self.hard_stop = conn, hard_stop
        self.limit, self.warn_at = monthly_limit, int(monthly_limit * warn_fraction)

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
