"""Stale marker (R3, A9): prices older than the threshold get a small red dot."""
from __future__ import annotations

from datetime import datetime, timedelta


def is_stale(fetched_at: datetime | None, now: datetime, hours: float = 36) -> bool:
    if fetched_at is None:
        return False  # nothing fetched yet: "Warming up" poster, not a stale dot
    return now - fetched_at > timedelta(hours=hours)
