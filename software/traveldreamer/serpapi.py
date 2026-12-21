"""SerpApi google_travel_explore client, plus a fixture client that spends no quota.

Both expose explore(region, outbound, ret) -> raw JSON dict. HTTP is injectable for tests.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ENDPOINT = "https://serpapi.com/search.json"


class FetchError(RuntimeError):
    pass


def default_get_json(url: str, params: dict) -> dict:
    full = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(full, headers={"User-Agent": "traveldreamer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


class SerpApiClient:
    def __init__(self, api_key: str, areas: dict, origin_code: str = "CLT", get_json=default_get_json,
                 max_stops: int | None = None):
        if not api_key:
            raise FetchError("SERPAPI_KEY is not set")
        self.key, self.areas, self.origin, self.get_json = api_key, areas, origin_code, get_json
        self.max_stops = max_stops           # None or a negative number: any number of stops

    def explore(self, region: str, outbound: date, ret: date) -> dict:
        params = {"engine": "google_travel_explore", "departure_id": self.origin, "type": "1",
                  "outbound_date": outbound.isoformat(), "return_date": ret.isoformat(),
                  "adults": 1, "currency": "USD", "hl": "en", "gl": "us", "api_key": self.key}
        if self.max_stops is not None and self.max_stops >= 0:
            params["stops"] = min(self.max_stops, 2) + 1          # SerpApi: 1 nonstop only, 2 one stop or fewer, 3 two or fewer
        if self.areas.get(region):
            params["arrival_area_id"] = self.areas[region]
        data = self.get_json(ENDPOINT, params)
        if data.get("error"):
            raise FetchError(str(data["error"]))
        if "destinations" not in data:
            raise FetchError("response has no destinations")
        return data


    def insights(self, code: str, outbound: date, ret: date) -> dict:
        """One google_flights search for CLT to `code`: Google's price level and daily price history."""
        params = {"engine": "google_flights", "departure_id": self.origin, "arrival_id": code, "type": "1",
                  "outbound_date": outbound.isoformat(), "return_date": ret.isoformat(),
                  "adults": 1, "currency": "USD", "hl": "en", "gl": "us", "api_key": self.key}
        data = self.get_json(ENDPOINT, params)
        if data.get("error"):
            raise FetchError(str(data["error"]))
        if "price_insights" not in data:
            raise FetchError("response has no price insights")
        return data


class FixtureClient:
    """Replays saved fixtures (real API JSON). Used for laptop/VM soak runs.

    Outage drill: while the file data/fail_fetch exists, every fetch fails.
    """

    def __init__(self, fixture_dir: Path | None = None, fail_flag: Path | None = None):
        from .config import ROOT
        from .simulate_year import FIXTURE_FILES
        self.dir, self.files = Path(fixture_dir or ROOT / "fixtures"), FIXTURE_FILES
        self.fail_flag = Path(fail_flag or ROOT / "data" / "fail_fetch")

    def explore(self, region: str, outbound: date, ret: date) -> dict:
        if self.fail_flag.exists():
            raise FetchError(f"simulated outage ({self.fail_flag} exists)")
        return json.loads((self.dir / self.files[region]).read_text())
