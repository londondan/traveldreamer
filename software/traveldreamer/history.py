"""Price-history report (H6): how much history we have and who would earn a deal stamp.

    python -m traveldreamer.history [--all] [--db data/traveldreamer.db]

By default only destinations with at least one earlier day of history are listed; --all lists
every destination. Use it to check the stamp by hand before trusting it.
"""
from __future__ import annotations

import argparse

from . import deals
from .config import load_config
from .db import connect


def report(conn, cfg: dict | None = None, show_all: bool = False) -> str:
    s = deals.settings(cfg)
    rows = []
    for (code, city) in conn.execute(
            "SELECT DISTINCT f.destination_code, d.city FROM fare_quote f"
            " LEFT JOIN destination d ON d.code = f.destination_code ORDER BY 1"):
        b = deals.baseline(conn, code, s["lookback_days"])
        if b and (show_all or b.days):
            rows.append((code, city or "", b, deals.deal_for(b, cfg)))
    rows.sort(key=lambda r: (-r[2].days, -(r[2].pct() or 0), r[0]))
    total = conn.execute("SELECT COUNT(DISTINCT destination_code) FROM fare_quote").fetchone()[0]
    days = conn.execute("SELECT COUNT(DISTINCT substr(fetched_at, 1, 10)) FROM fare_quote").fetchone()[0]
    ready = sum(1 for r in rows if r[2].days >= s["min_days"])
    out = [f"{total} destinations over {days} fetch days; {ready} have at least {s['min_days']} earlier days "
           f"(needed for a stamp); {sum(1 for r in rows if r[3])} earn a stamp now "
           f"(at least {s['min_pct']:.0%} below the median).", ""]
    if not rows:
        out.append("No destination has an earlier day to compare with yet.")
        return "\n".join(out)
    out.append(f"{'code':<5}{'city':<22}{'win':>4}{'days':>6}{'median':>8}{'latest':>8}{'vs usual':>10}  stamp")
    for code, city, b, deal in rows:
        pct = b.pct()
        vs = "" if pct is None else ("same" if round(pct, 2) == 0 else f"{-pct:+.0%}")
        out.append(f"{code:<5}{city[:21]:<22}{b.window_id:>4}{b.days:>6}{b.median if b.median else '':>8}"
                   f"{b.price:>8}{vs:>10}  {('YES ' + str(deal.pct) + '%') if deal else ''}")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="list destinations with no earlier day too")
    ap.add_argument("--db", help="database path (default: from config.toml)")
    a = ap.parse_args()
    cfg = load_config()
    print(report(connect(a.db or cfg["storage"]["db_path"]), cfg, a.all))


if __name__ == "__main__":
    main()
