"""Check config.toml before the hourly tick uses it, and keep running on the last good copy (V1 O4).

An error (a window that ends before it starts, a negative price cap, an unknown region) means the file is not
used: the tick runs on the last copy that passed, saved in data/config.lastgood.toml, and logs one line per
problem. A warning (an unknown map style, which falls back safely) is only logged. With no good copy yet the
tick stops and the screen keeps its last picture.

    python -m traveldreamer.config_check        # check the file by hand, e.g. after editing on the Pi
"""
from __future__ import annotations

import hashlib
import logging
import shutil
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import ROOT, load_config

log = logging.getLogger(__name__)
GOOD = ROOT / "data" / "config.lastgood.toml"
REGIONS = {"europe", "asia", "southamerica", "africa", "northamerica"}


class ConfigError(RuntimeError):
    pass


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def validate(cfg: dict) -> tuple:
    """(errors, warnings): lists of plain sentences naming the setting and what is wrong."""
    from . import basemap
    errors, warnings = [], []

    def need(cond, msg):
        if not cond:
            errors.append(msg)

    def section(name):
        s = cfg.get(name)
        if not isinstance(s, dict):
            errors.append(f"[{name}] is missing")
            return {}
        return s

    o = section("origin")
    need(isinstance(o.get("code"), str) and len(o.get("code", "")) == 3 and o["code"].isalpha() and o["code"].isupper(),
         "origin.code must be a 3-letter airport code such as CLT")
    need(_num(o.get("lat")) and -90 <= o.get("lat", 999) <= 90, "origin.lat must be a number from -90 to 90")
    need(_num(o.get("lon")) and -180 <= o.get("lon", 999) <= 180, "origin.lon must be a number from -180 to 180")

    s = section("selection")
    need(_num(s.get("max_price")) and s.get("max_price", 0) > 0, "selection.max_price must be a positive number")
    need(_num(s.get("layover_hours_per_stop", 5)) and s.get("layover_hours_per_stop", 5) >= 0, "selection.layover_hours_per_stop must be 0 or more")
    need(_int(s.get("no_repeat_days")) and s.get("no_repeat_days", -1) >= 0, "selection.no_repeat_days must be 0 or more")
    need(_num(s.get("p_europe")) and 0 <= s.get("p_europe", -1) <= 1, "selection.p_europe must be between 0 and 1")
    need(_num(s.get("min_km")) and s.get("min_km", -1) >= 0, "selection.min_km must be 0 or more")
    need(_int(s.get("lead_days")) and s.get("lead_days", -1) >= 0, "selection.lead_days must be 0 or more")

    sc = section("schedule")
    try:
        ZoneInfo(sc.get("timezone", ""))
    except Exception:
        errors.append(f"schedule.timezone {sc.get('timezone')!r} is not a known timezone (for example America/New_York)")
    need(_num(sc.get("stale_after_hours")) and sc.get("stale_after_hours", 0) > 0,
         "schedule.stale_after_hours must be a positive number")

    f = section("fetch")
    need(f.get("source") in ("fixtures", "serpapi"), f"fetch.source {f.get('source')!r} must be \"fixtures\" or \"serpapi\"")
    need(_int(f.get("raw_keep_days")) and f.get("raw_keep_days", 0) > 0, "fetch.raw_keep_days must be a positive whole number")
    need(_int(f.get("max_stops", -1)) and f.get("max_stops", -1) >= -1, "fetch.max_stops must be a whole number, -1 or more")
    areas = f.get("areas", {})
    unknown = sorted(set(areas) - REGIONS) if isinstance(areas, dict) else []
    need(isinstance(areas, dict) and not unknown, f"fetch.areas has unknown regions {unknown}; known: {sorted(REGIONS)}"
         if unknown else "fetch.areas must be a table of region = id")
    if f.get("source") == "serpapi" and isinstance(areas, dict):
        missing = sorted(r for r in REGIONS - {"northamerica"} if not areas.get(r))
        need(not missing, f"fetch.areas needs an id for {missing} when fetch.source is \"serpapi\"")

    d = section("display")
    need(d.get("backend") in ("png", "inky"), f"display.backend {d.get('backend')!r} must be \"png\" or \"inky\"")
    need(d.get("width") == 800 and d.get("height") == 480, "display width and height must be 800 and 480 (the panel)")
    if d.get("map_style", "borders") not in basemap.STYLES:
        warnings.append(f"display.map_style {d.get('map_style')!r} is unknown ({', '.join(basemap.STYLES)}); the screen uses 'borders'")

    need(section("weather").get("source") in ("openmeteo", "off"), "weather.source must be \"openmeteo\" or \"off\"")
    need(isinstance(section("storage").get("db_path"), str) and section("storage").get("db_path"), "storage.db_path must be a path")

    w = cfg.get("windows", [])
    need(len(w) >= 1, "there must be at least one [[windows]] entry")
    for x in w:
        need(x.start <= x.end, f"window {x.name!r} ends ({x.end}) before it starts ({x.start})")
    ordered = sorted(w, key=lambda x: x.start)
    for a, b in zip(ordered, ordered[1:]):
        need(a.end < b.start, f"windows {a.name!r} and {b.name!r} overlap")
    return errors, warnings


def load_checked(path: Path | None = None, good: Path | None = None) -> tuple:
    """(config, problems). `problems` is empty when the file is fine; otherwise the file was rejected and the
    config comes from the last good copy. Raises ConfigError when there is nothing good to fall back on."""
    path, good = Path(path) if path else ROOT / "config.toml", Path(good) if good else GOOD
    problems = []
    try:
        cfg = load_config(path)
        errors, warnings = validate(cfg)
    except Exception as e:                           # a TOML syntax error, a bad date
        cfg, errors, warnings = None, [f"config.toml could not be read: {e}"], []
    for w in warnings:
        log.warning("config: %s", w)
    if cfg is not None and not errors:
        good.parent.mkdir(parents=True, exist_ok=True)
        if not good.exists() or good.read_bytes() != path.read_bytes():
            shutil.copyfile(path, good)
        return cfg, []
    problems = errors
    for e in problems:
        log.error("config rejected: %s", e)
    if not good.exists():
        raise ConfigError("config.toml has problems and there is no earlier good copy: " + "; ".join(problems))
    cfg = load_config(good)
    log.error("running on the last good config (%s)", good)
    return cfg, problems


def problem_key(problems: list) -> str:
    return "config:" + hashlib.sha1("\n".join(problems).encode()).hexdigest()[:10]


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    try:
        cfg = load_config()
        errors, warnings = validate(cfg)
    except Exception as e:
        errors, warnings = [f"config.toml could not be read: {e}"], []
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print("config.toml is fine." if not errors else f"{len(errors)} problem(s): the tick would ignore this file.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
