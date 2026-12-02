"""Daily trio picker (S1-S7). Ported from prototypes/daily_picker.py.

Picks are made once a day. Pure function of (candidates, history, today, rng, config):
no clock, no database, so it is fully testable.
"""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from datetime import date

from .exclusions import Exclusions
from .spread import SpreadRule

EUROPE = "europe"
ROTATING = ["asia", "southamerica", "africa", "northamerica"]


@dataclass(frozen=True)
class PickerConfig:
    max_price: int = 1800
    no_repeat_days: int = 30
    p_europe: float = 0.8
    min_origin_km: float = 1500
    spread: SpreadRule = SpreadRule()
    tries_non_europe: int = 200
    tries_europe: int = 300

    @classmethod
    def from_cfg(cls, cfg: dict) -> "PickerConfig":
        s, sp = cfg["selection"], cfg["selection"]["spread"]
        return cls(max_price=s["max_price"], no_repeat_days=s["no_repeat_days"], p_europe=s["p_europe"],
                   min_origin_km=sp["min_origin_km"],
                   spread=SpreadRule(s["min_km"], sp["bearing_max"], sp["km_start"], sp["km_per_deg"]))


@dataclass(frozen=True)
class DayPick:
    slots: tuple          # Destinations in slot order (slot 1 first); 2 or 3 long, empty if nothing works
    level: int            # 0 strict; 1-4 ladder steps used; 5 two picks (or none)
    europe_day: bool


def regions_for_day(rnd: random.Random) -> list:
    """D2: Europe plus 2 rotating regions are fetched each day."""
    return [EUROPE] + rnd.sample(ROTATING, 2)


def eligible(dests, cfg: PickerConfig, exclusions: Exclusions | None = None) -> list:
    ex = exclusions or Exclusions()
    return [d for d in dests
            if d.price <= cfg.max_price and d.dist >= cfg.min_origin_km and not ex.blocks(d)]


def _triple(cands, ok, rnd, tries):
    for _ in range(tries):
        if len(cands) < 3:
            return None
        t = rnd.sample(cands, 3)
        if all(ok(x, y) for x, y in itertools.combinations(t, 2)):
            return t
    return None


def _europe_last(lvl, non, eu_all, today_all, fresh, strict, loose, rnd, tries):
    """Two non-Europe picks first, then the 'Europe' pick last. Returns [b, c, last] or None.

    Ladder: 1 strict | 2 last slot any compatible region | 3 repeats allowed, Europe only
            | 4 spread relaxed to distance only, repeats, any region | 5 two picks.
    """
    ok = loose if lvl >= 4 else strict
    nonpool = non if lvl < 3 else [d for d in today_all if d.region != EUROPE]
    for _ in range(tries):
        if len(nonpool) < 2:
            break
        b, c = rnd.sample(nonpool, 2)
        if not ok(b, c):
            continue
        if lvl == 1:
            cands = [e for e in eu_all if fresh(e)]
        elif lvl == 2:
            cands = [e for e in today_all if e.code not in (b.code, c.code) and fresh(e)]
        elif lvl == 3:
            cands = list(eu_all)
        else:
            cands = [e for e in today_all if e.code not in (b.code, c.code)]
        cands = [e for e in cands if ok(e, b) and ok(e, c)]
        if cands:
            return [b, c, rnd.choice(cands)]
    if lvl == 5:
        return rnd.sample(nonpool, 2) if len(nonpool) >= 2 else None
    return None


def pick_day(dests, last_shown: dict, today: date, rnd: random.Random, cfg: PickerConfig,
             exclusions: Exclusions | None = None) -> DayPick:
    """last_shown maps airport code -> date it was last in a trio."""
    pool = eligible(dests, cfg, exclusions)
    fresh = lambda d: (today - last_shown[d.code]).days >= cfg.no_repeat_days if d.code in last_shown else True
    non = [d for d in pool if d.region != EUROPE and fresh(d)]
    eu_all = [d for d in pool if d.region == EUROPE]
    strict = cfg.spread.ok
    loose = cfg.spread.distance_only().ok

    europe_day = rnd.random() < cfg.p_europe
    if not europe_day:
        t = _triple(non, strict, rnd, cfg.tries_non_europe)
        if t:
            return DayPick(tuple(t), 0, False)
        europe_day = True  # nothing to show without Europe either: fall through the ladder

    for lvl in range(1, 6):
        t = _europe_last(lvl, non, eu_all, pool, fresh, strict, loose, rnd, cfg.tries_europe)
        if t:
            if len(t) == 3:
                t = [t[2], t[0], t[1]]   # S3: the last-picked pick takes slot 1
            return DayPick(tuple(t), lvl - 1 if lvl < 5 else 5, True)
    return DayPick((), 5, True)
