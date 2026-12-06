"""SQLite reads and writes for fares, windows and daily picks.

Write helpers do not commit; the caller commits (QuotaCounter.record does, which makes a
fetch's rows and its usage record land together).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from .config import Window
from .fares import Destination, make_destination


def upsert_window(conn, w: Window) -> int:
    conn.execute("INSERT OR IGNORE INTO travel_window(name, start_date, end_date) VALUES (?,?,?)",
                 (w.name, w.start.isoformat(), w.end.isoformat()))
    return conn.execute("SELECT id FROM travel_window WHERE start_date=? AND end_date=?",
                        (w.start.isoformat(), w.end.isoformat())).fetchone()[0]


def save_fares(conn, dests, window_id: int, window: Window, fetched_at: datetime, region: str) -> None:
    for d in dests:
        conn.execute("INSERT OR REPLACE INTO destination(code, city, country, region, lat, lon) VALUES (?,?,?,?,?,?)",
                     (d.code, d.name, d.country, d.region, d.pos[0], d.pos[1]))
        conn.execute(
            "INSERT INTO fare_quote(destination_code, window_id, price, outbound_date, return_date, stops,"
            " duration_min, airline, search_url, fetched_at, region) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (d.code, window_id, d.price, window.start.isoformat(), window.end.isoformat(), d.stops,
             d.duration_min, d.airline, d.link, fetched_at.isoformat(), region))


def save_raw(conn, fetched_at: datetime, region: str, data: dict) -> None:
    conn.execute("INSERT INTO raw_response(fetched_at, region, body) VALUES (?,?,?)",
                 (fetched_at.isoformat(), region, json.dumps(data)))


def prune_raw(conn, now: datetime, keep_days: int = 30) -> int:
    cur = conn.execute("DELETE FROM raw_response WHERE fetched_at < ?", ((now - timedelta(days=keep_days)).isoformat(),))
    conn.commit()
    return cur.rowcount


def backup(conn, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    out = sqlite3.connect(str(dest))
    with out:
        conn.backup(out)
    out.close()


def region_fetched(conn, day: date, region: str) -> bool:
    return conn.execute("SELECT 1 FROM api_usage WHERE endpoint=? AND ok=1 AND at >= ? AND at < ?",
                        (f"explore:{region}", day.isoformat(), (day + timedelta(days=1)).isoformat())
                        ).fetchone() is not None


def endpoint_tried(conn, day: date, endpoint: str) -> bool:
    """Any call to `endpoint` on this local day, successful or not (so a failing call is not retried hourly)."""
    return conn.execute("SELECT 1 FROM api_usage WHERE endpoint=? AND substr(at, 1, 10)=?",
                        (endpoint, day.isoformat())).fetchone() is not None


_FARE_SQL = ("SELECT f.destination_code, d.city, d.country, f.region, f.price, d.lat, d.lon, f.stops,"
             " f.duration_min, f.airline, f.search_url, f.fetched_at FROM fare_quote f"
             " JOIN destination d ON d.code = f.destination_code")


def _dest(origin, r) -> Destination:
    return make_destination(origin, code=r[0], name=r[1], country=r[2], region=r[3], price=r[4],
                            lat=r[5], lon=r[6], stops=r[7], duration_min=r[8], airline=r[9], link=r[10])


def fares_for_day(conn, day: date, origin: tuple) -> list:
    rows = conn.execute(_FARE_SQL + " WHERE f.fetched_at >= ? AND f.fetched_at < ? ORDER BY f.fetched_at, f.id",
                        (day.isoformat(), (day + timedelta(days=1)).isoformat())).fetchall()
    latest = {r[0]: r for r in rows}                 # last row per airport wins
    return [_dest(origin, r) for r in latest.values()]


def latest_fare(conn, code: str, origin: tuple):
    r = conn.execute(_FARE_SQL + " WHERE f.destination_code=? ORDER BY f.fetched_at DESC, f.id DESC LIMIT 1",
                     (code,)).fetchone()
    return _dest(origin, r) if r else None


def last_fetch_time(conn):
    r = conn.execute("SELECT MAX(fetched_at) FROM fare_quote").fetchone()[0]
    return datetime.fromisoformat(r) if r else None


def latest_window(conn):
    r = conn.execute("SELECT w.name, w.start_date, w.end_date FROM fare_quote f"
                     " JOIN travel_window w ON w.id=f.window_id ORDER BY f.fetched_at DESC, f.id DESC LIMIT 1"
                     ).fetchone()
    return Window(r[0], date.fromisoformat(r[1]), date.fromisoformat(r[2])) if r else None


def save_pick(conn, day: date, slots) -> None:
    conn.execute("DELETE FROM daily_pick WHERE day=?", (day.isoformat(),))
    for i, d in enumerate(slots, 1):
        conn.execute("INSERT INTO daily_pick(day, slot, destination_code) VALUES (?,?,?)",
                     (day.isoformat(), i, d.code))
    conn.commit()


def pick_codes(conn, day: date) -> list:
    return [r[0] for r in conn.execute("SELECT destination_code FROM daily_pick WHERE day=? ORDER BY slot",
                                       (day.isoformat(),))]


def latest_pick_day(conn, upto: date):
    r = conn.execute("SELECT MAX(day) FROM daily_pick WHERE day <= ?", (upto.isoformat(),)).fetchone()[0]
    return date.fromisoformat(r) if r else None


def last_shown(conn, before: date) -> dict:
    return {c: date.fromisoformat(d) for c, d in conn.execute(
        "SELECT destination_code, MAX(day) FROM daily_pick WHERE day < ? GROUP BY destination_code",
        (before.isoformat(),))}


def known_for(conn, codes) -> dict:
    """airport code -> [(text, icon tag), ...] from destination_content (A6); missing codes are absent."""
    out = {}
    for c in codes:
        r = conn.execute("SELECT known_for FROM destination_content WHERE code=?", (c,)).fetchone()
        if r:
            out[c] = [(x["text"], x.get("icon")) for x in json.loads(r[0])]
    return out
