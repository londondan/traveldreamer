"""Current temperature from Open-Meteo (D6): free, no key, data under CC BY 4.0.

Read once per scheduled redraw and cached, so a repeated tick draws the same picture (R9).
Weather is decoration: any failure falls back to a recent reading, or to no weather line.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from .serpapi import default_get_json

log = logging.getLogger(__name__)
ENDPOINT = "https://api.open-meteo.com/v1/forecast"
MAX_AGE = timedelta(hours=3)           # older than this is no longer "now"


class OpenMeteoClient:
    def __init__(self, get_json=default_get_json):
        self.get_json = get_json

    def current(self, places: dict) -> dict:
        """places: code -> (lat, lon). Returns code -> temperature in whole degrees F."""
        codes = list(places)
        data = self.get_json(ENDPOINT, {
            "latitude": ",".join(f"{places[c][0]:.4f}" for c in codes),
            "longitude": ",".join(f"{places[c][1]:.4f}" for c in codes),
            "current": "temperature_2m", "temperature_unit": "fahrenheit"})
        rows = data if isinstance(data, list) else [data]
        if len(rows) != len(codes):
            raise ValueError("unexpected number of weather results")
        return {c: round(r["current"]["temperature_2m"]) for c, r in zip(codes, rows)}


def _cached(conn, codes) -> dict:
    out = {}
    for c in codes:
        r = conn.execute("SELECT fetched_at, temp_f FROM weather_reading WHERE code=?", (c,)).fetchone()
        if r:
            out[c] = (datetime.fromisoformat(r[0]), r[1])
    return out


def temperatures(conn, client, places: dict, now: datetime, since: datetime) -> dict:
    """code -> temp F. Calls the client only if some place has no reading made at or after `since`."""
    have = _cached(conn, places)
    if any(c not in have or have[c][0] < since for c in places):
        try:
            for code, temp in client.current(places).items():
                conn.execute("INSERT OR REPLACE INTO weather_reading(code, fetched_at, temp_f) VALUES (?,?,?)",
                             (code, now.isoformat(), temp))
            conn.commit()
            have = _cached(conn, places)
        except Exception as e:
            log.warning("weather fetch failed: %s", e)
    return {c: t for c, (at, t) in have.items() if timedelta(0) <= now - at <= MAX_AGE}


def lines(temps: dict, codes, origin_code: str, origin_name: str) -> dict:
    """code -> the poster's weather line."""
    here = temps.get(origin_code)
    out = {}
    for c in codes:
        if c in temps:
            out[c] = f"Now {temps[c]}°F there" + (f" · {here}°F in {origin_name}" if here is not None else "")
    return out
