"""Replay a year of daily picks from the saved fixtures (acceptance item 3).

    python -m traveldreamer.simulate_year [--days 365] [--runs 20]
"""
from __future__ import annotations

import argparse
import collections
import json
import random
from datetime import date, timedelta
from pathlib import Path

from .config import ROOT, load_config
from .exclusions import Exclusions
from .fares import merge_unique, parse_explore
from .picker import EUROPE, PickerConfig, pick_day, regions_for_day

FIXTURE_FILES = {"europe": "explore_exact_europe.json", "asia": "explore_exact_asia.json",
                 "southamerica": "explore_exact_southamerica.json", "africa": "explore_exact_africa.json",
                 "northamerica": "explore_exact_nofilter.json"}


def load_fixture_regions(origin: tuple, fixture_dir: Path | None = None) -> dict:
    d = Path(fixture_dir or ROOT / "fixtures")
    return {r: parse_explore(json.loads((d / f).read_text()), r, origin) for r, f in FIXTURE_FILES.items()}


def simulate_year(by_region: dict, cfg: PickerConfig, exclusions: Exclusions, days: int = 365,
                  seed: int = 0, start: date = date(2027, 1, 1)) -> list:
    rnd = random.Random(seed)
    last: dict = {}
    out = []
    for i in range(days):
        today = start + timedelta(days=i)
        fetched = merge_unique(by_region[r] for r in regions_for_day(rnd))
        p = pick_day(fetched, last, today, rnd, cfg, exclusions)
        for d in p.slots:
            last[d.code] = today
        out.append(p)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=365)
    ap.add_argument("--runs", type=int, default=20)
    a = ap.parse_args()
    c = load_config()
    origin = (c["origin"]["lat"], c["origin"]["lon"])
    by_region, cfg, ex = load_fixture_regions(origin), PickerConfig.from_cfg(c), Exclusions.load()
    lv, sizes, eu = collections.Counter(), collections.Counter(), 0
    n = a.days * a.runs
    for r in range(a.runs):
        for p in simulate_year(by_region, cfg, ex, a.days, seed=r):
            lv[p.level] += 1
            sizes[len(p.slots)] += 1
            eu += any(d.region == EUROPE for d in p.slots)
    print(f"{n} simulated days")
    print("ladder level: " + ", ".join(f"{k}: {100 * v / n:.1f}%" for k, v in sorted(lv.items())))
    print("picks shown: " + ", ".join(f"{k}: {100 * v / n:.1f}%" for k, v in sorted(sizes.items())))
    print(f"days with a European pick: {100 * eu / n:.0f}%")


if __name__ == "__main__":
    main()
