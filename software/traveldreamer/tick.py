"""The hourly tick: fetch (if due), pick, store, render, show. Idempotent: run it any time.

The screen is a pure function of the time and what is in SQLite, so a missed or doubled run
is harmless (R9 skips the panel when the picture is unchanged).

    python -m traveldreamer.tick [--now 2027-01-05T03:00:00-05:00]
"""
from __future__ import annotations

import argparse
import logging
import os
import random
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from . import alerts, archive, climate, content, dbsize, deals, insights, scene, store, weather
from .clock import SystemClock
from .config import load_env
from .config_check import ConfigError, load_checked, problem_key
from .db import connect
from .display import make_display
from .exclusions import Exclusions
from .fares import parse_explore
from .picker import PickerConfig, pick_day, regions_for_day
from .quota import QuotaCounter, QuotaExceeded, alert_levels
from .render import render_screen
from .schedule import current_redraw
from .serpapi import FixtureClient, SerpApiClient
from .stale import is_stale
from .windows import NoWindowError, target_window

log = logging.getLogger("traveldreamer")
FETCH_FIRST_HOUR, FETCH_LAST_HOUR = 3, 11      # section 7: 03:00, hourly retries until 11:00


@dataclass
class TickResult:
    fetched: list = field(default_factory=list)     # regions fetched this tick
    failed: list = field(default_factory=list)
    picked: bool = False
    slot: int = 0
    refreshed: bool = False
    stale: bool = False
    warming_up: bool = False
    quota_blocked: bool = False
    insights: list = field(default_factory=list)    # destinations whose Google price insights were stored
    alerts: list = field(default_factory=list)      # phone notices sent this tick (stale hours, quota levels)


def _fetch_and_pick(now, cfg, conn, client, quota, ex, res: TickResult) -> None:
    today = now.date()
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    try:
        window = target_window(today, cfg["windows"], cfg["selection"]["lead_days"])
    except NoWindowError as e:
        log.error("%s", e)
        return
    regions = regions_for_day(random.Random(f"{today.isoformat()}:regions"))   # stable across retries
    wid = store.upsert_window(conn, window)
    for region in regions:
        if store.region_fetched(conn, today, region):
            continue
        try:
            quota.check(now)
        except QuotaExceeded as e:
            log.error("quota: %s", e)
            res.quota_blocked = True
            break
        try:
            data = client.explore(region, window.start, window.end)
            dests = parse_explore(data, region, origin)
        except Exception as e:                      # any API/network/parse failure: keep last good trio
            log.warning("fetch %s failed: %s", region, e)
            quota.record(now, f"explore:{region}", ok=False)
            res.failed.append(region)
            continue
        store.save_raw(conn, now, region, data)
        store.save_fares(conn, dests, wid, window, now, region)
        quota.record(now, f"explore:{region}", ok=True)   # commits the rows and the usage together
        res.fetched.append(region)
    if not all(store.region_fetched(conn, today, r) for r in regions):
        return
    pick = pick_day(store.fares_for_day(conn, today, origin), store.last_shown(conn, today), today,
                    random.Random(f"{today.isoformat()}:pick"), PickerConfig.from_cfg(cfg), ex)
    if pick.slots:
        store.save_pick(conn, today, pick.slots)
        res.picked = True
        log.info("picked %s (ladder level %d)", [d.code for d in pick.slots], pick.level)
    else:
        log.warning("no trio could be picked today")


def _fetch_insights(now, cfg, conn, client, quota, res: TickResult) -> None:
    """One google_flights search per picked destination per day (V1 H-series), off unless configured.

    Each destination gets one attempt a day, successful or not, so a failing route cannot burn quota hourly.
    """
    if not deals.settings(cfg)["google_insights"] or not hasattr(client, "insights"):
        return
    today = now.date()
    try:
        window = target_window(today, cfg["windows"], cfg["selection"]["lead_days"])
    except NoWindowError:
        return
    wid = store.upsert_window(conn, window)
    for code in store.pick_codes(conn, today):
        endpoint = f"insight:{code}"
        if store.endpoint_tried(conn, today, endpoint):
            continue
        try:
            quota.check(now)
        except QuotaExceeded as e:
            log.error("quota: %s", e)
            res.quota_blocked = True
            return
        try:
            ins = insights.parse(client.insights(code, window.start, window.end))
            if ins is None:
                raise ValueError("no usable price insights in the response")
        except Exception as e:
            log.warning("insights %s failed: %s", code, e)
            quota.record(now, endpoint, ok=False)
            continue
        insights.save(conn, code, wid, now, ins)
        quota.record(now, endpoint, ok=True)
        res.insights.append(code)


def tick(now: datetime, cfg: dict, conn, display, client, exclusions: Exclusions | None = None,
         weather_client=None, notifier=None) -> TickResult:
    res = TickResult()
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    q = cfg["quota"]
    quota = QuotaCounter.from_cfg(conn, q)
    ex = exclusions or Exclusions.load()
    today = now.date()

    store.prune_raw(conn, now, cfg["fetch"]["raw_keep_days"])
    db_path = cfg["storage"]["db_path"]
    if now.hour == 1 and db_path != ":memory:":
        store.backup(conn, Path(db_path).with_suffix(".bak"))          # A7 nightly copy

    if FETCH_FIRST_HOUR <= now.hour <= FETCH_LAST_HOUR and not store.pick_codes(conn, today):
        _fetch_and_pick(now, cfg, conn, client, quota, ex, res)

    if FETCH_FIRST_HOUR <= now.hour <= FETCH_LAST_HOUR and store.pick_codes(conn, today):
        _fetch_insights(now, cfg, conn, client, quota, res)

    day = store.latest_pick_day(conn, today)
    trio = [store.latest_fare(conn, c, origin) for c in store.pick_codes(conn, day)] if day else []
    last = store.last_fetch_time(conn)
    res.stale = is_stale(last, now, cfg["schedule"]["stale_after_hours"])
    res.alerts = (alerts.check_stale(conn, notifier, last, now, cfg) + alert_levels(conn, notifier, now, q)
                  + dbsize.check(conn, notifier, now, cfg))
    window = store.latest_window(conn)
    r = current_redraw(now, cfg["schedule"]["timezone"])
    res.slot, res.warming_up = r.slot, not trio
    trio = content.rename(trio)
    codes = [t.code for t in trio]
    content.sync(conn, codes)
    forecast = {}
    if trio and weather_client:
        home = cfg["origin"]["code"]
        places = {home: origin, **{t.code: t.pos for t in trio}}
        temps = weather.temperatures(conn, weather_client, places, now, r.at)
        forecast = weather.lines(temps, codes, home, cfg["origin"]["name"])
    known = store.known_for(conn, codes)
    if cfg.get("display", {}).get("season_hooks", True):
        known = content.with_hooks(known, window)
    img = render_screen(r.slot, trio or None, window, f"{last:%b} {last.day}, {last:%-I:%M %p}" if last else "",
                        res.stale, origin, cfg["origin"]["code"],
                        known, forecast, deals.for_codes(conn, codes, cfg),
                        climate.lines(codes, window) if cfg.get("display", {}).get("typical_weather", True) else {},
                        cfg.get("display", {}).get("map_style", "borders"),
                        scene.load() if cfg.get("display", {}).get("poster_art", False) else None)
    res.refreshed = display.show(img)
    if res.refreshed:                                   # V1 O2: keep a copy of every screen that reached the panel
        archive.save(img, now, r.slot, codes, cfg)
    return res


def make_client(cfg: dict):
    if cfg["fetch"]["source"] == "serpapi":
        load_env()
        return SerpApiClient(os.environ.get("SERPAPI_KEY", ""), cfg["fetch"]["areas"], cfg["origin"]["code"],
                             max_stops=cfg["fetch"].get("max_stops"))
    return FixtureClient()


def make_weather_client(cfg: dict):
    return weather.OpenMeteoClient() if cfg["weather"]["source"] == "openmeteo" else None


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", help="ISO time override, for testing")
    a = ap.parse_args()
    try:
        cfg, problems = load_checked()                  # V1 O4: a bad edit never takes the frame down
    except ConfigError as e:
        log.error("%s", e)
        raise SystemExit(1)
    now = datetime.fromisoformat(a.now) if a.now else SystemClock(cfg["schedule"]["timezone"]).now()
    conn, notifier = connect(cfg["storage"]["db_path"]), alerts.make_notifier(cfg)
    if problems:
        alerts.send_once(conn, notifier, problem_key(problems), now, "Travel Dreamer: config.toml rejected",
                         "Running on the last good copy. " + "; ".join(problems)[:400])
    res = tick(now, cfg, conn, make_display(cfg), make_client(cfg),
               weather_client=make_weather_client(cfg), notifier=notifier)
    log.info("tick %s: %s", now.isoformat(timespec="minutes"), res)


if __name__ == "__main__":
    main()
