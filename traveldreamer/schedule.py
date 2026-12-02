"""Daily redraw schedule (requirements section 7). 16 redraws a day.

00:00 slot 1 | 03:00 fetch + new trio, slot 1 | 07:00 slot 2 | 08:00 slot 3
09:00-20:00 slots 1,2,3 repeating (20:00 lands on slot 3, which stays to midnight).
"""
from __future__ import annotations

from datetime import date, datetime, time
from typing import NamedTuple
from zoneinfo import ZoneInfo


class Redraw(NamedTuple):
    at: datetime
    slot: int
    new_trio: bool  # True at the 03:00 fetch-and-pick


def redraws_for_day(day: date, tz: str = "America/New_York") -> list[Redraw]:
    z = ZoneInfo(tz)
    at = lambda h: datetime.combine(day, time(h), tzinfo=z)
    out = [Redraw(at(0), 1, False), Redraw(at(3), 1, True),
           Redraw(at(7), 2, False), Redraw(at(8), 3, False)]
    for h in range(9, 21):
        out.append(Redraw(at(h), (h - 9) % 3 + 1, False))
    return out


def current_redraw(now: datetime, tz: str = "America/New_York") -> Redraw:
    """The scheduled redraw whose screen should be showing at `now` (the latest one at or before it)."""
    due = [r for r in redraws_for_day(now.date(), tz) if r.at <= now]
    return due[-1]
