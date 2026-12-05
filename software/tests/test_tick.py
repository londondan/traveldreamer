import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import store
from traveldreamer.config import load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.serpapi import FetchError, FixtureClient, SerpApiClient
from traveldreamer.tick import tick

NY = ZoneInfo("America/New_York")
CFG = load_config()
CFG["storage"] = {"db_path": ":memory:"}
EX = Exclusions.load()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])


def at(day, hour):
    return datetime(2026, 12, day, hour, 0, tzinfo=NY)


class Flaky:
    """Fixture client that can be told to fail some regions, and counts calls."""
    def __init__(self, fail=()):
        self.inner, self.fail, self.calls = FixtureClient(), set(fail), []

    def explore(self, region, outbound, ret):
        self.calls.append(region)
        if region in self.fail or "*" in self.fail:
            raise FetchError("boom")
        return self.inner.explore(region, outbound, ret)


@pytest.fixture
def env(tmp_path):
    return connect(), PngDisplay(tmp_path)


def run(env, now, client, cfg=CFG):
    conn, disp = env
    return tick(now, cfg, conn, disp, client, EX)


def test_first_boot_shows_warming_up_without_calling_api(env):
    c = Flaky()
    r = run(env, at(1, 0), c)
    assert r.warming_up and c.calls == [] and r.refreshed


def test_0300_fetches_europe_plus_two_regions_and_picks(env):
    c = Flaky()
    r = run(env, at(1, 3), c)
    assert len(c.calls) == 3 and c.calls[0] == "europe" and len(set(c.calls)) == 3
    assert r.picked and not r.warming_up and r.slot == 1 and r.refreshed
    assert len(store.pick_codes(env[0], date(2026, 12, 1))) == 3
    assert QuotaCountOf(env[0]) == 3


def QuotaCountOf(conn):
    return conn.execute("SELECT COUNT(*) FROM api_usage").fetchone()[0]


def test_repeated_tick_is_idempotent(env):
    c = Flaky()
    run(env, at(1, 3), c)
    r = run(env, at(1, 3), c)
    assert len(c.calls) == 3 and not r.refreshed       # no new calls, panel not refreshed again


def test_slots_follow_schedule_through_the_day(env):
    c = Flaky()
    run(env, at(1, 3), c)
    slots = {h: run(env, at(1, h), c).slot for h in (4, 7, 8, 9, 10, 11, 20, 23)}
    assert slots == {4: 1, 7: 2, 8: 3, 9: 1, 10: 2, 11: 3, 20: 3, 23: 3}
    assert len(c.calls) == 3                             # one fetch cycle a day


def test_only_changed_hours_refresh_the_panel(env):
    c = Flaky()
    run(env, at(1, 3), c)
    assert not run(env, at(1, 4), c).refreshed           # still slot 1, same picture
    assert run(env, at(1, 7), c).refreshed               # slot 2


def test_failed_fetch_retries_hourly_only_missing_regions(env):
    c = Flaky(fail={"*"})
    r = run(env, at(1, 3), c)
    assert not r.picked and r.warming_up and len(r.failed) == 3
    c.fail = set()
    c.calls.clear()
    r = run(env, at(1, 4), c)
    assert r.picked and len(c.calls) == 3


def test_partial_failure_retries_only_failed_region(env):
    c = Flaky(fail={"europe"})
    run(env, at(1, 3), c)
    assert not store.pick_codes(env[0], date(2026, 12, 1))
    c.fail = set()
    c.calls.clear()
    r = run(env, at(1, 4), c)
    assert c.calls == ["europe"] and r.picked


def test_no_retry_after_1100(env):
    c = Flaky(fail={"*"})
    run(env, at(1, 3), c)
    c.calls.clear()
    run(env, at(1, 12), c)
    assert c.calls == []


def test_outage_keeps_yesterdays_trio_and_marks_stale_after_36h(env):
    c = Flaky()
    run(env, at(1, 3), c)
    yesterday = store.pick_codes(env[0], date(2026, 12, 1))
    c.fail = {"*"}
    r = run(env, at(2, 9), c)                            # 30 h after the fetch
    assert not r.picked and not r.warming_up and not r.stale
    assert store.pick_codes(env[0], date(2026, 12, 2)) == []
    r = run(env, at(2, 20), c)                           # 41 h after
    assert r.stale and not r.warming_up
    assert store.latest_pick_day(env[0], date(2026, 12, 2)) == date(2026, 12, 1)
    assert len(yesterday) == 3


def test_before_0300_shows_old_trio_then_new_trio_at_0300(env):
    c = Flaky()
    run(env, at(1, 3), c)
    run(env, at(2, 1), c)
    assert store.latest_pick_day(env[0], date(2026, 12, 2)) == date(2026, 12, 1)
    r = run(env, at(2, 3), c)
    assert r.picked and store.pick_codes(env[0], date(2026, 12, 2))


def test_new_day_avoids_yesterdays_picks(env):
    c = Flaky()
    run(env, at(1, 3), c)
    run(env, at(2, 3), c)
    d1 = set(store.pick_codes(env[0], date(2026, 12, 1)))
    d2 = set(store.pick_codes(env[0], date(2026, 12, 2)))
    assert not d1 & d2


def test_quota_hard_stop_blocks_calls(env):
    cfg = dict(CFG, quota=dict(CFG["quota"], hard_stop=2))
    c = Flaky()
    r = run(env, at(1, 3), c, cfg)
    assert len(c.calls) == 2 and r.quota_blocked and not r.picked


def test_regions_are_stable_for_a_day_and_vary_across_days(env):
    c1, c2 = Flaky(fail={"*"}), Flaky(fail={"*"})
    run(env, at(1, 3), c1)
    run((connect(), env[1]), at(1, 3), c2)
    assert c1.calls == c2.calls
    seen = set()
    for d in range(1, 15):
        c = Flaky(fail={"*"})
        run((connect(), env[1]), at(d, 3), c)
        seen.add(tuple(c.calls))
    assert len(seen) > 1


def test_prices_shown_are_the_latest_fetched(env):
    conn, _ = env
    c = Flaky()
    run(env, at(1, 3), c)
    code = store.pick_codes(conn, date(2026, 12, 1))[0]
    before = store.latest_fare(conn, code, ORIGIN).price
    conn.execute("UPDATE fare_quote SET price = price + 100, fetched_at = ? WHERE destination_code=?",
                 (at(1, 5).isoformat(), code))
    assert store.latest_fare(conn, code, ORIGIN).price == before + 100


def test_raw_json_pruned_after_30_days_and_backup_written(tmp_path):
    cfg = dict(CFG, storage={"db_path": str(tmp_path / "td.db")})
    conn = connect(cfg["storage"]["db_path"])
    disp = PngDisplay(tmp_path / "png")
    c = Flaky()
    tick(at(1, 3), cfg, conn, disp, c, EX)
    assert conn.execute("SELECT COUNT(*) FROM raw_response").fetchone()[0] == 3
    tick(datetime(2027, 1, 2, 1, 0, tzinfo=NY), cfg, conn, disp, c, EX)    # 32 days on, 01:00
    assert conn.execute("SELECT COUNT(*) FROM raw_response").fetchone()[0] == 0
    assert (tmp_path / "td.bak").exists()
    assert conn.execute("SELECT COUNT(*) FROM fare_quote").fetchone()[0] > 0   # parsed rows kept forever


def test_window_in_config_runs_out_gracefully(env):
    r = tick(datetime(2028, 6, 1, 3, tzinfo=NY), CFG, env[0], env[1], Flaky(), EX)
    assert not r.picked and r.warming_up


def test_serpapi_client_builds_request_and_reports_errors():
    seen = {}

    def fake(url, params):
        seen.clear()
        seen.update(params)
        return {"destinations": []}

    client = SerpApiClient("KEY", CFG["fetch"]["areas"], "CLT", fake)
    client.explore("europe", date(2027, 3, 14), date(2027, 3, 21))
    assert seen["arrival_area_id"] == "/m/02j9z" and seen["adults"] == 1 and seen["type"] == "1"
    assert seen["outbound_date"] == "2027-03-14" and seen["departure_id"] == "CLT"
    client.explore("northamerica", date(2027, 3, 14), date(2027, 3, 21))
    assert "arrival_area_id" not in seen
    with pytest.raises(FetchError):
        SerpApiClient("KEY", {}, "CLT", lambda u, p: {"error": "Invalid API key"}).explore("europe", date(2027, 3, 14), date(2027, 3, 21))
    with pytest.raises(FetchError):
        SerpApiClient("", {}, "CLT")


def test_outage_flag_fails_fixture_fetches(tmp_path):
    flag = tmp_path / "fail_fetch"
    client = FixtureClient(fail_flag=flag)
    client.explore("europe", date(2027, 3, 14), date(2027, 3, 21))
    flag.touch()
    with pytest.raises(FetchError):
        client.explore("europe", date(2027, 3, 14), date(2027, 3, 21))
