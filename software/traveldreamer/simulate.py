"""Simulate one day on the laptop from fixtures: 16 PNGs in schedule order (acceptance item 2).

    python -m traveldreamer.simulate [--date 2026-12-01] [--out out/day]

00:00 shows the previous day's trio, 03:00 onward the new one, as on the real frame.
"""
from __future__ import annotations

import argparse
import random
from datetime import date, timedelta

from . import climate, content, scene
from .config import load_config
from .display import PngDisplay
from .exclusions import Exclusions
from .fares import merge_unique
from .picker import PickerConfig, pick_day, regions_for_day
from .render import render_screen
from .schedule import redraws_for_day
from .simulate_year import load_fixture_regions
from .windows import target_window


def _trio_for(day: date, by_region, pcfg, ex):
    rnd = random.Random(f"{day.isoformat()}:regions")
    fetched = merge_unique(by_region[r] for r in regions_for_day(rnd))
    return list(pick_day(fetched, {}, day, random.Random(f"{day.isoformat()}:pick"), pcfg, ex).slots)


def simulate_day(day: date, display, cfg: dict | None = None) -> list:
    cfg = cfg or load_config()
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    by_region, pcfg, ex = load_fixture_regions(origin), PickerConfig.from_cfg(cfg), Exclusions.load()
    window = target_window(day, cfg["windows"], cfg["selection"]["lead_days"])
    new, old = _trio_for(day, by_region, pcfg, ex), _trio_for(day - timedelta(days=1), by_region, pcfg, ex)
    shown = []
    known_for = content.with_hooks(content.load(), window) if cfg.get("display", {}).get("season_hooks", True) \
        else content.load()
    shows = cfg.get("display", {})
    for r in redraws_for_day(day, cfg["schedule"]["timezone"]):
        is_new = r.at.hour >= 3
        updated = f"{day:%b} {day.day}, 3:00 AM" if is_new else f"{day - timedelta(days=1):%b} {(day - timedelta(days=1)).day}, 3:00 AM"
        trio = content.rename(new if is_new else old)
        typical = climate.lines([t.code for t in trio], window) if shows.get("typical_weather", True) else {}
        img = render_screen(r.slot, trio, window, updated, False, origin, cfg["origin"]["code"], known_for, None, None,
                            typical, shows.get("map_style", "borders"),
                            scene.load() if shows.get("poster_art", False) else None)
        if display.show(img):
            shown.append(r)
    return shown


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--out", default="out/day")
    a = ap.parse_args()
    shown = simulate_day(date.fromisoformat(a.date), PngDisplay(a.out))
    print(f"{len(shown)} refreshes written to {a.out}")


if __name__ == "__main__":
    main()
