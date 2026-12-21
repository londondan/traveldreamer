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
    layover_hours_per_stop: float = 5.0     # 0 turns the long-trip check off
    no_repeat_days: int = 30
    p_europe: float = 0.8
    min_origin_km: float = 1500
    spread: SpreadRule = SpreadRule()
    tries_non_europe: int = 200
    tries_europe: int = 300

    @classmethod
    def from_cfg(cls, cfg: dict) -> "PickerConfig":
        s, sp = cfg["selection"], cfg["selection"]["spread"]
        return cls(max_price=s["max_price"], layover_hours_per_stop=s.get("layover_hours_per_stop", 5.0), no_repeat_days=s["no_repeat_days"], p_europe=s["p_europe"],
                   min_origin_km=sp["min_origin_km"],
                   spread=SpreadRule(s["min_km"], sp["bearing_max"], sp["km_start"], sp["km_per_deg"]))


LADDER = {1: "strict: fresh candidates, full spread rule", 2: "last slot may be any compatible region",
          3: "repeats allowed, Europe only", 4: "spread relaxed to distance only, repeats allowed",
          5: "two picks only"}


@dataclass(frozen=True)
class DayPick:
    slots: tuple          # Destinations in slot order (slot 1 first); 2 or 3 long, empty if nothing works
    level: int            # 0 strict; 1-4 ladder steps used; 5 two picks (or none)
    europe_day: bool


def regions_for_day(rnd: random.Random) -> list:
    """D2: Europe plus 2 rotating regions are fetched each day."""
    return [EUROPE] + rnd.sample(ROTATING, 2)


FLY_KMH, FLY_SLACK_H = 800, 0.7      # a rough nonstop time: distance at 800 km/h plus taxi, climb and descent


def excess_hours(d) -> float | None:
    """Hours the trip takes beyond a nonstop flight of that distance, or None when the fare has no duration."""
    if not d.duration_min:
        return None
    return d.duration_min / 60 - (d.dist / FLY_KMH + FLY_SLACK_H)


def too_long(d, hours_per_stop: float) -> str | None:
    """The fare only tells us total time and stop count, not each layover. Each stop gets `hours_per_stop` for the
    layover plus its detour; anything beyond that means a layover that is too long for a realistic trip."""
    extra = excess_hours(d)
    if not hours_per_stop or extra is None:
        return None
    allowed = max(d.stops if d.stops is not None else 1, 0) * hours_per_stop
    if extra > allowed + 0.5:
        n = d.stops if d.stops is not None else "?"
        return (f"{d.duration_min // 60}h {d.duration_min % 60:02d}m with {n} stop(s): {extra:.0f}h more than flying it nonstop, "
                f"over the {hours_per_stop:g}h per stop allowed")
    return None


def exclusion_reason(d, cfg: PickerConfig, exclusions: Exclusions | None = None) -> str | None:
    """Why a destination can never be picked today, or None when it is eligible (used by `pickwhy`)."""
    ex = exclusions or Exclusions()
    if d.price > cfg.max_price:
        return f"over the ${cfg.max_price} price cap"
    if d.dist < cfg.min_origin_km:
        return f"closer than {cfg.min_origin_km:.0f} km"
    if ex.blocks(d):
        return "on the never-show list"
    return too_long(d, cfg.layover_hours_per_stop)


def eligible(dests, cfg: PickerConfig, exclusions: Exclusions | None = None) -> list:
    return [d for d in dests if exclusion_reason(d, cfg, exclusions) is None]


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
             exclusions: Exclusions | None = None, trace: list | None = None) -> DayPick:
    """last_shown maps airport code -> date it was last in a trio.

    `trace`, when a list is given, collects plain sentences saying what was drawn and which ladder steps
    failed (V1 O3). It never changes the pick: the random numbers are drawn in the same order either way.
    """
    note = trace.append if trace is not None else (lambda _s: None)
    pool = eligible(dests, cfg, exclusions)
    fresh = lambda d: (today - last_shown[d.code]).days >= cfg.no_repeat_days if d.code in last_shown else True
    non = [d for d in pool if d.region != EUROPE and fresh(d)]
    eu_all = [d for d in pool if d.region == EUROPE]
    strict = cfg.spread.ok
    loose = cfg.spread.distance_only().ok

    draw = rnd.random()
    europe_day = draw < cfg.p_europe
    note(f"Europe draw {draw:.3f} against p_europe {cfg.p_europe}: {'Europe day' if europe_day else 'non-Europe day'}")
    if not europe_day:
        t = _triple(non, strict, rnd, cfg.tries_non_europe)
        if t:
            note(f"non-Europe triple found in {len(non)} fresh candidates: {', '.join(d.code for d in t)}")
            return DayPick(tuple(t), 0, False)
        note(f"no spread-compatible non-Europe triple among {len(non)} fresh candidates: falling back to the Europe ladder")
        europe_day = True  # nothing to show without Europe either: fall through the ladder

    for lvl in range(1, 6):
        t = _europe_last(lvl, non, eu_all, pool, fresh, strict, loose, rnd, cfg.tries_europe)
        note(f"ladder step {lvl} ({LADDER[lvl]}): " + (f"picked {', '.join(d.code for d in t)}" if t else "nothing fits"))
        if t:
            if len(t) == 3:
                t = [t[2], t[0], t[1]]   # S3: the last-picked pick takes slot 1
            return DayPick(tuple(t), lvl - 1 if lvl < 5 else 5, True)
    return DayPick((), 5, True)
