"""Fare rows from SerpApi google_travel_explore, parsed into Destination objects (D3)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .geo import bearing, km


@dataclass(frozen=True)
class Destination:
    code: str
    name: str
    country: str
    region: str
    price: int
    pos: tuple            # (lat, lon)
    dist: float           # km from origin
    brg: float            # bearing from origin
    stops: int | None = None
    duration_min: int | None = None
    airline: str | None = None
    link: str | None = None


def make_destination(origin: tuple, *, code, name, country, region, price, lat, lon, **extra) -> Destination:
    pos = (lat, lon)
    return Destination(code=code, name=name, country=country, region=region, price=price, pos=pos,
                       dist=km(origin, pos), brg=bearing(origin, pos), **extra)


def parse_explore(data: dict, region: str, origin: tuple) -> list:
    """Priced rows only, one per airport code. Stops/duration are kept for our own filtering."""
    out, seen = [], set()
    for x in data.get("destinations", []):
        code = (x.get("destination_airport") or {}).get("code")
        if "flight_price" not in x or not code or code in seen:
            continue
        seen.add(code)
        g = x["gps_coordinates"]
        out.append(make_destination(
            origin, code=code, name=x["name"], country=x["country"], region=region,
            price=x["flight_price"], lat=g["latitude"], lon=g["longitude"],
            stops=x.get("number_of_stops"), duration_min=x.get("flight_duration"),
            airline=x.get("airline"), link=x.get("link")))
    return out


def merge_unique(groups: Iterable) -> list:
    """Combine several regional result lists, keeping the first row per airport code."""
    seen, out = set(), []
    for g in groups:
        for d in g:
            if d.code not in seen:
                seen.add(d.code)
                out.append(d)
    return out
