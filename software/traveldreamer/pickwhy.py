"""Explain a day's trio (V1 O3): what was on offer, what was ruled out and why, what was drawn.

    python -m traveldreamer.pickwhy                 # today
    python -m traveldreamer.pickwhy 2027-01-10      # any day that has fares stored

The picker is a pure function of that day's fares, what had been shown before, and a random seed built from the
date, so the day is replayed exactly and each step is printed. The replay is compared with the pick that was
stored: they differ only if the code or config.toml changed since (a new price cap, say).
"""
from __future__ import annotations

import argparse
import random
from datetime import date

from . import store
from .exclusions import Exclusions
from .picker import PickerConfig, exclusion_reason, pick_day


def explain(conn, day: date, cfg: dict, exclusions: Exclusions | None = None) -> str:
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    pc, ex = PickerConfig.from_cfg(cfg), exclusions or Exclusions.load()
    fares = store.fares_for_day(conn, day, origin)
    out = [f"Pick for {day:%A %b %-d, %Y}", ""]
    if not fares:
        return "\n".join(out + ["No fares were stored for this day, so nothing could be picked."])
    shown = store.last_shown(conn, day)
    out.append(f"Fares on offer: {len(fares)} destinations")
    by_region: dict = {}
    for d in sorted(fares, key=lambda d: (d.region, d.price)):
        why = exclusion_reason(d, pc, ex)
        if why is None and d.code in shown and (day - shown[d.code]).days < pc.no_repeat_days:
            why = f"held back, shown {(day - shown[d.code]).days} days ago (repeat window {pc.no_repeat_days})"
            by_region.setdefault(d.region, []).append((d, why, True))
        else:
            by_region.setdefault(d.region, []).append((d, why, False))
    for region, rows in sorted(by_region.items()):
        ok = [d for d, why, _ in rows if why is None]
        out.append(f"  {region}: {len(ok)} eligible (cheapest first) " + " ".join(f"{d.code}${d.price}" for d in ok))
        for d, why, held in rows:
            if why:
                out.append(f"      {d.code} {d.name} ${d.price}, {d.dist:.0f} km: " + ("" if held else "ruled out: ") + why)
    trace: list = []
    pick = pick_day(fares, shown, day, random.Random(f"{day.isoformat()}:pick"), pc, ex, trace)
    out += ["", "What happened:"] + [f"  {t}" for t in trace]
    out += ["", f"Replay: {', '.join(f'{d.code} (${d.price})' for d in pick.slots) or 'no trio'}"
                f" (ladder level {pick.level})"]
    stored = store.pick_codes(conn, day)
    codes = [d.code for d in pick.slots]
    out.append(f"Stored pick: {', '.join(stored) or 'none'}  ->  " +
               ("the replay matches." if stored == codes else
                "the replay differs (the code or config changed since, or a fare changed after the pick)."))
    return "\n".join(out)


def main() -> None:
    from .config import load_config
    from .db import connect
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("day", nargs="?", help="YYYY-MM-DD (default today)")
    ap.add_argument("--db", help="database path (default: from config.toml)")
    a = ap.parse_args()
    cfg = load_config()
    day = date.fromisoformat(a.day) if a.day else date.today()
    print(explain(connect(a.db or cfg["storage"]["db_path"]), day, cfg))


if __name__ == "__main__":
    main()
