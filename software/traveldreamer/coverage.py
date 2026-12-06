"""Content coverage report (V1 C1): which destinations we may show but have no text for.

    python -m traveldreamer.coverage [--days 30] [--db data/traveldreamer.db]

Looks at every destination priced in the last N days (counted back from the newest fare stored).
"Eligible" means the picker could choose it today. "Priced out" means everything else about it
qualifies (far enough, not excluded) and only the price is over the cap, so it joins the pool when
fares dip. Both lists show what to write into content/known_for.txt first.
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta

from . import content, store
from .config import load_config
from .db import connect
from .exclusions import Exclusions
from .picker import PickerConfig
from .render import name_fits


def analyse(conn, cfg: dict, days: int = 30, ex: Exclusions | None = None, have: dict | None = None) -> dict:
    ex = ex or Exclusions.load()
    have = content.load() if have is None else have
    pc = PickerConfig.from_cfg(cfg)
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    newest = conn.execute("SELECT MAX(substr(fetched_at, 1, 10)) FROM fare_quote").fetchone()[0]
    out = {"newest": newest, "days": days, "eligible": [], "priced_out": [], "all": 0, "bad_names": []}
    if not newest:
        return out
    since = (date.fromisoformat(newest) - timedelta(days=days)).isoformat()
    codes = [r[0] for r in conn.execute(
        "SELECT DISTINCT destination_code FROM fare_quote WHERE substr(fetched_at, 1, 10) >= ? ORDER BY 1", (since,))]
    for d in content.rename([store.latest_fare(conn, c, origin) for c in codes]):
        out["all"] += 1
        if ex.blocks(d) or d.dist < pc.min_origin_km:
            continue
        row = {"code": d.code, "name": d.name, "country": d.country, "price": d.price, "has_text": d.code in have}
        out["eligible" if d.price <= pc.max_price else "priced_out"].append(row)
        if not name_fits(d.name):
            out["bad_names"].append(row)
    for k in ("eligible", "priced_out"):
        out[k].sort(key=lambda r: (r["has_text"], r["price"]))
    out["cap"] = pc.max_price
    return out


def render(a: dict) -> str:
    if not a["newest"]:
        return "No fares stored yet."
    pool = a["eligible"]
    done = sum(r["has_text"] for r in pool)
    pct = f"{done / len(pool):.0%}" if pool else "n/a"
    out = [f"{a['all']} destinations priced in the {a['days']} days to {a['newest']}; "
           f"{len(pool)} eligible now (price at most ${a['cap']:,}, far enough, not excluded); "
           f"{done} have text ({pct}).", ""]
    missing = [r for r in pool if not r["has_text"]]
    out.append("Eligible, no text (write these first):" if missing else "Eligible, no text: none.")
    out += [f"  {r['code']}  {r['name']}, {r['country']}  ${r['price']:,}" for r in missing]
    po = [r for r in a["priced_out"] if not r["has_text"]]
    out += ["", "Over the price cap, no text (will matter when fares drop):" if po
            else "Over the price cap, no text: none."]
    out += [f"  {r['code']}  {r['name']}, {r['country']}  ${r['price']:,}  (${r['price'] - a['cap']:,} over)"
            for r in sorted(po, key=lambda r: r["price"])]
    if a["bad_names"]:
        out += ["", "Names too long to show in full (add a short name in known_for.txt):"]
        out += [f"  {r['code']}  {r['name']}" for r in a["bad_names"]]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--db", help="database path (default: from config.toml)")
    a = ap.parse_args()
    cfg = load_config()
    print(render(analyse(connect(a.db or cfg["storage"]["db_path"]), cfg, a.days)))


if __name__ == "__main__":
    main()
