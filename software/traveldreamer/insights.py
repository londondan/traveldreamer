"""Google Flights price insights (V1 W3): Google's own history for one route and window.

One `google_flights` search per route returns `price_insights`: a low/typical/high label, a
typical price range and about two months of daily prices. We keep the parsed result so the deal
stamp can compare today's price with that history from the first day, instead of waiting for our
own history to build. Parsing is tolerant: anything missing means "no insight", never a crash.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime, timezone


@dataclass(frozen=True)
class Insight:
    level: str | None                    # "low", "typical" or "high" (Google's label)
    typical_low: int | None
    typical_high: int | None
    lowest: int                          # the route's price on the day of the call
    history: tuple                       # ((date, price), ...) oldest first, last point is the latest day


def parse(data) -> Insight | None:
    pi = (data or {}).get("price_insights") if isinstance(data, dict) else None
    if not isinstance(pi, dict) or not isinstance(pi.get("lowest_price"), (int, float)):
        return None
    hist = []
    for pt in pi.get("price_history") or []:
        try:
            hist.append((datetime.fromtimestamp(pt[0], timezone.utc).date(), int(pt[1])))
        except (TypeError, ValueError, IndexError, OverflowError, OSError):
            continue
    hist.sort()
    rng = pi.get("typical_price_range") or [None, None]
    return Insight(pi.get("price_level"), rng[0], rng[1] if len(rng) > 1 else None,
                   int(pi["lowest_price"]), tuple(hist))


def save(conn, code: str, window_id: int, now: datetime, ins: Insight) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO price_insight(code, window_id, day, fetched_at, price_level, typical_low,"
        " typical_high, lowest_price, history) VALUES (?,?,?,?,?,?,?,?,?)",
        (code, window_id, now.date().isoformat(), now.isoformat(), ins.level, ins.typical_low, ins.typical_high,
         ins.lowest, json.dumps([[d.isoformat(), p] for d, p in ins.history])))
    conn.commit()


def latest(conn, code: str):
    """(window_id, day, Insight) for the newest stored insight of this destination, or None."""
    r = conn.execute("SELECT window_id, day, price_level, typical_low, typical_high, lowest_price, history"
                     " FROM price_insight WHERE code=? ORDER BY day DESC LIMIT 1", (code,)).fetchone()
    if not r:
        return None
    hist = tuple((date.fromisoformat(d), p) for d, p in json.loads(r[6]))
    return r[0], date.fromisoformat(r[1]), Insight(r[2], r[3], r[4], r[5], hist)
