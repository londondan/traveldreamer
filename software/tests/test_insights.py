import copy
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import deals, insights, store
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.serpapi import FetchError, FixtureClient, SerpApiClient
from traveldreamer.tick import tick

from test_deals import SPRING, dest, seed

SAVED = json.loads((Path(__file__).resolve().parent.parent / "fixtures" / "google_flights_CLT_LIS.json").read_text())
NY = ZoneInfo("America/New_York")
EX = Exclusions.load()


def cheap(price):
    """The saved Lisbon response with today's price changed."""
    d = copy.deepcopy(SAVED)
    d["price_insights"]["lowest_price"] = price
    d["price_insights"]["price_history"][-1][1] = price
    return d


def test_saved_response_parses():
    ins = insights.parse(SAVED)
    assert ins.level == "typical" and (ins.typical_low, ins.typical_high) == (560, 1050)
    assert ins.lowest == 784 and len(ins.history) == 61 and ins.history[-1][1] == 784
    assert ins.history[0][0] == date(2026, 10, 7) and ins.history[-1][0] == date(2026, 12, 6)
    assert list(ins.history) == sorted(ins.history)


@pytest.mark.parametrize("data", [None, {}, [], {"price_insights": None}, {"price_insights": {}},
                                  {"price_insights": {"lowest_price": "n/a"}}])
def test_missing_or_odd_insights_parse_to_none(data):
    assert insights.parse(data) is None


def test_odd_history_points_are_skipped_not_fatal():
    d = {"price_insights": {"lowest_price": 500, "price_history": [[1791345600, 500], ["x", 3], [1], None]}}
    assert len(insights.parse(d).history) == 1


def test_saved_response_is_typical_so_no_stamp():
    d, usable = deals.deal_from_insight(insights.parse(SAVED))
    assert usable and d is None                      # $784 against a median of $784


def test_cheap_day_earns_a_google_stamp():
    d, usable = deals.deal_from_insight(insights.parse(cheap(600)))
    assert usable and d.source == "google" and d.days == 60
    assert d.median == 784 and d.pct == 23            # 1 - 600/784 = 23.5%, rounded down


def test_short_history_is_not_usable_so_callers_can_fall_back():
    d = cheap(600)
    d["price_insights"]["price_history"] = d["price_insights"]["price_history"][-10:]
    assert deals.deal_from_insight(insights.parse(d)) == (None, False)


def test_todays_price_is_left_out_of_the_baseline():
    base, _ = deals.deal_from_insight(insights.parse(cheap(600)))
    wild = cheap(600)
    wild["price_insights"]["price_history"][-1][1] = 1                  # an absurd last point must not move the median
    assert deals.deal_from_insight(insights.parse(wild))[0].median == base.median == 784


def test_disabled_gives_nothing():
    assert deals.deal_from_insight(insights.parse(cheap(500)), {"deals": {"enabled": False}}) == (None, False)


def test_stored_round_trip():
    conn = connect()
    wid = store.upsert_window(conn, SPRING)
    now = datetime(2026, 12, 6, 3, 0, tzinfo=NY)
    insights.save(conn, "LIS", wid, now, insights.parse(SAVED))
    insights.save(conn, "LIS", wid, now, insights.parse(cheap(700)))     # same day replaces
    w, day, ins = insights.latest(conn, "LIS")
    assert (w, day, ins.lowest, len(ins.history)) == (wid, date(2026, 12, 6), 700, 61)
    assert insights.latest(conn, "MAD") is None


def _with_fare_and_insight(window_ok=True, insight_day_offset=0, data=None, own=None):
    conn = connect()
    start = datetime(2026, 12, 6, 3, 0, tzinfo=NY)
    seed(conn, own or [900], start=start)                            # latest fare day = Dec 6 (or later with own)
    wid = store.upsert_window(conn, SPRING if window_ok else Window("Summer", date(2027, 6, 13), date(2027, 6, 20)))
    last = conn.execute("SELECT fetched_at FROM fare_quote ORDER BY fetched_at DESC LIMIT 1").fetchone()[0]
    when = datetime.fromisoformat(last) + timedelta(days=insight_day_offset)
    insights.save(conn, "LIS", wid, when, insights.parse(data or cheap(600)))
    return conn


def test_stored_insight_gives_a_stamp_with_no_own_history():
    conn = _with_fare_and_insight()
    d = deals.for_codes(conn, ["LIS"])["LIS"]
    assert d.source == "google" and d.pct == 23


def test_google_no_stamp_is_final_even_if_own_history_would_stamp():
    conn = _with_fare_and_insight(data=SAVED, own=[1000] * 5 + [600])    # own history says 40% off, Google says typical
    assert "LIS" not in deals.for_codes(conn, ["LIS"])


def test_falls_back_to_own_history_when_insight_is_unusable():
    short = cheap(600)
    short["price_insights"]["price_history"] = short["price_insights"]["price_history"][-5:]
    conn = _with_fare_and_insight(data=short, own=[1000] * 5 + [700])
    d = deals.for_codes(conn, ["LIS"])["LIS"]
    assert d.source == "own" and d.pct == 30


@pytest.mark.parametrize("kwargs", [{"window_ok": False}, {"insight_day_offset": -3}])
def test_insight_for_another_window_or_too_old_is_ignored(kwargs):
    conn = _with_fare_and_insight(**kwargs)
    assert "LIS" not in deals.for_codes(conn, ["LIS"])


# ---- the API client ----

def test_client_asks_google_flights_for_the_route_and_dates():
    seen = {}

    def fake(url, params):
        seen.update(params)
        return SAVED

    c = SerpApiClient("SECRET", {}, "CLT", get_json=fake)
    assert c.insights("LIS", date(2027, 3, 14), date(2027, 3, 21)) is SAVED
    assert seen["engine"] == "google_flights" and seen["departure_id"] == "CLT" and seen["arrival_id"] == "LIS"
    assert (seen["outbound_date"], seen["return_date"], seen["type"], seen["adults"]) == ("2027-03-14", "2027-03-21", "1", 1)


@pytest.mark.parametrize("reply", [{"error": "Google hasn't returned any results"}, {"best_flights": []}])
def test_client_errors_are_fetch_errors(reply):
    c = SerpApiClient("SECRET", {}, "CLT", get_json=lambda u, p: reply)
    with pytest.raises(FetchError):
        c.insights("LIS", date(2027, 3, 14), date(2027, 3, 21))


# ---- the tick ----

class WithInsights:
    """Fixture fares plus a fake google_flights call; counts calls."""
    def __init__(self, reply=None, fail=()):
        self.inner, self.reply, self.fail, self.calls = FixtureClient(), reply or cheap(600), set(fail), []

    def explore(self, region, outbound, ret):
        return self.inner.explore(region, outbound, ret)

    def insights(self, code, outbound, ret):
        self.calls.append(code)
        if code in self.fail or "*" in self.fail:
            raise FetchError("boom")
        return self.reply


def _cfg(on):
    cfg = load_config()
    cfg["storage"] = {"db_path": ":memory:"}
    cfg["deals"] = {**cfg.get("deals", {}), "google_insights": on}
    return cfg


def _run(conn, tmp_path, client, cfg, hour=3, day=1):
    return tick(datetime(2026, 12, day, hour, 0, tzinfo=NY), cfg, conn, PngDisplay(tmp_path), client, EX)


def _usage(conn, like):
    return conn.execute("SELECT COUNT(*) FROM api_usage WHERE endpoint LIKE ?", (like,)).fetchone()[0]


def test_off_by_default_makes_no_insight_calls(tmp_path):
    assert load_config()["deals"]["google_insights"] is False
    conn, c = connect(), WithInsights()
    _run(conn, tmp_path, c, _cfg(False))
    assert c.calls == [] and _usage(conn, "insight:%") == 0


def test_on_fetches_one_per_pick_then_not_again_that_day(tmp_path):
    conn, c = connect(), WithInsights()
    r = _run(conn, tmp_path, c, _cfg(True))
    picks = store.pick_codes(conn, date(2026, 12, 1))
    assert len(picks) == 3 and sorted(c.calls) == sorted(picks) == sorted(r.insights)
    assert _usage(conn, "insight:%") == 3
    _run(conn, tmp_path, c, _cfg(True), hour=4)       # a later hourly tick the same day
    assert len(c.calls) == 3 and _usage(conn, "insight:%") == 3
    _run(conn, tmp_path, c, _cfg(True), hour=3, day=2)   # next day: new picks, new lookups
    assert len(c.calls) > 3


def test_a_failing_route_is_tried_once_a_day_and_the_rest_still_run(tmp_path):
    conn = connect()
    probe = WithInsights()
    _run(connect(), tmp_path, probe, _cfg(True))
    bad = probe.calls[0]
    c = WithInsights(fail=[bad])
    r = _run(conn, tmp_path, c, _cfg(True))
    _run(conn, tmp_path, c, _cfg(True), hour=4)
    assert c.calls.count(bad) == 1 and len(r.insights) == 2
    assert conn.execute("SELECT ok FROM api_usage WHERE endpoint=?", (f"insight:{bad}",)).fetchone() == (0,)


def test_insights_respect_the_quota_hard_stop(tmp_path):
    conn, c = connect(), WithInsights()
    cfg = _cfg(True)
    cfg["quota"] = {**cfg["quota"], "hard_stop": 4}    # 3 region fetches use 3; one insight fits, then it stops
    r = _run(conn, tmp_path, c, cfg)
    assert len(c.calls) == 1 and r.quota_blocked


def test_a_client_without_insights_is_skipped_quietly(tmp_path):
    conn = connect()
    r = _run(conn, tmp_path, FixtureClient(), _cfg(True))
    assert r.picked and r.insights == [] and _usage(conn, "insight:%") == 0


def test_stamp_reaches_the_screen_end_to_end(tmp_path):
    conn, c = connect(), WithInsights()
    _run(conn, tmp_path, c, _cfg(True))
    picks = store.pick_codes(conn, date(2026, 12, 1))
    found = deals.for_codes(conn, picks)
    assert set(found) == set(picks) and all(d.source == "google" and d.pct == 23 for d in found.values())
