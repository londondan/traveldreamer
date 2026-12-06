"""Deal score from our own price history (V1 W3, requirements H1 to H4).

"Below usual" compares today's price for a destination with what that same destination cost
in the same travel window on earlier days. Only like is compared with like: a new window
(Spring to Summer) starts with no history, so no stamp, until enough days have passed.

One price per day is used (the last stored that day), so hourly refreshes of the same fare
cannot count as separate observations. Today's own price is never part of its baseline.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass
from datetime import date, timedelta

from . import insights

DEFAULTS = {"enabled": True, "min_pct": 0.15, "min_days": 5, "lookback_days": 30,
            "google_insights": False, "insights_min_points": 14}


@dataclass(frozen=True)
class Baseline:
    """What we know about one destination in its latest window."""
    code: str
    window_id: int
    price: int                  # latest stored price
    day: date                   # the day that price was stored
    days: int                   # earlier days with a price, inside the look-back
    median: int | None          # median of those earlier daily prices (None when there are none)

    def pct(self) -> float | None:
        """Fraction below usual (positive = cheaper than usual), None without a baseline."""
        return None if not self.median else 1 - self.price / self.median


@dataclass(frozen=True)
class Deal:
    pct: int                    # whole percent below usual, rounded down
    median: int
    days: int
    source: str = "own"         # "own" (our stored fares) or "google" (price insights)


def settings(cfg: dict | None) -> dict:
    return {**DEFAULTS, **((cfg or {}).get("deals") or {})}


def baseline(conn, code: str, lookback_days: int = DEFAULTS["lookback_days"]) -> Baseline | None:
    """Latest price for `code` and the median of its earlier daily prices in the same window."""
    latest = conn.execute("SELECT window_id, price, substr(fetched_at, 1, 10) FROM fare_quote"
                          " WHERE destination_code=? ORDER BY fetched_at DESC, id DESC LIMIT 1", (code,)).fetchone()
    if not latest:
        return None
    window_id, price, day_s = latest
    day = date.fromisoformat(day_s)
    since = (day - timedelta(days=lookback_days)).isoformat()
    per_day = {}
    for d, p in conn.execute(
            "SELECT substr(fetched_at, 1, 10), price FROM fare_quote WHERE destination_code=? AND window_id IS ?"
            " AND substr(fetched_at, 1, 10) >= ? AND substr(fetched_at, 1, 10) < ? ORDER BY fetched_at, id",
            (code, window_id, since, day_s)):
        per_day[d] = p                                   # the last price of the day wins
    median = round(statistics.median(per_day.values())) if per_day else None
    return Baseline(code, window_id, price, day, len(per_day), median)


def deal_for(b: Baseline | None, cfg: dict | None = None) -> Deal | None:
    """The stamp to show, or None (too little history, or not cheap enough)."""
    s = settings(cfg)
    if not s["enabled"] or b is None or b.days < s["min_days"] or not b.median:
        return None
    return _deal(b.price, b.median, b.days, s, "own")


def _deal(price: int, median: int, days: int, s: dict, source: str) -> Deal | None:
    saved = median - price
    if round(saved / median, 9) < s["min_pct"]:            # rounded so 15.000...01% vs 14.999...9% cannot flip
        return None
    return Deal(saved * 100 // median, median, days, source)   # whole percent, rounded down, in integers


def deal_from_insight(ins, cfg: dict | None = None):
    """(Deal or None, usable). `usable` is False when Google's history is too short to judge, so the
    caller may fall back to our own history. When usable, the answer stands, including "no stamp".

    The route's price and its baseline both come from the same Google call, so like is compared with
    like. The last history point is the day's own price and is left out of the baseline.
    """
    s = settings(cfg)
    prior = [p for _, p in ins.history[:-1]]
    if not s["enabled"] or len(prior) < s["insights_min_points"]:
        return None, False
    median = round(statistics.median(prior))
    return (_deal(ins.lowest, median, len(prior), s, "google") if median else None), True


def for_codes(conn, codes, cfg: dict | None = None) -> dict:
    """airport code -> Deal, only for codes that earn a stamp."""
    s = settings(cfg)
    out = {}
    for c in codes:
        b = baseline(conn, c, s["lookback_days"])
        d, usable = None, False
        stored = insights.latest(conn, c)
        # Google's history is used when it is for the window now being priced and is at most 2 days old
        if b and stored and stored[0] == b.window_id and abs((stored[1] - b.day).days) <= 2:
            d, usable = deal_from_insight(stored[2], cfg)
        if not usable:
            d = deal_for(b, cfg)
        if d:
            out[c] = d
    return out
