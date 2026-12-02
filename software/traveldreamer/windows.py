"""Travel-window selection (D4): the first window starting at least `lead_days` away."""
from __future__ import annotations

from datetime import date, timedelta

from .config import Window


class NoWindowError(RuntimeError):
    """No configured window starts far enough ahead. Add next year's dates to config.toml."""


def target_window(today: date, windows: list[Window], lead_days: int = 90) -> Window:
    cutoff = today + timedelta(days=lead_days)
    for w in sorted(windows, key=lambda w: w.start):
        if w.start >= cutoff:
            return w
    raise NoWindowError(f"no window starts on or after {cutoff}; add dates to config.toml")
