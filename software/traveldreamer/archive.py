"""Screen archive (V1 O2): the last 30 days of what the frame showed, one PNG per panel refresh.

So when someone says "that one was nice", the screen can be found again. Only screens that actually reached the
panel are kept (an unchanged screen is skipped, like the panel itself), named
`2027-01-10_0900_slot1_LIS-HND-CPT.png`: date, time, which of the day's 16 redraw slots, and the airports.
Files older than `keep_days` are deleted by the date in their name. A failure here is logged and never stops
a tick.

    python -m traveldreamer.archive                      # list what is kept, newest first
    python -m traveldreamer.archive 2027-01-10 sheet.png # one day as a contact sheet
"""
from __future__ import annotations

import argparse
import logging
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from PIL import Image

from .config import ROOT

log = logging.getLogger(__name__)
DEFAULTS = {"enabled": True, "dir": "data/archive", "keep_days": 30}
_NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{4})_slot(\d+)_([A-Z-]*)\.png$")


def settings(cfg: dict) -> dict:
    s = {**DEFAULTS, **cfg.get("archive", {})}
    if not isinstance(s["keep_days"], int) or isinstance(s["keep_days"], bool) or s["keep_days"] < 1:
        log.error("config archive.keep_days = %r is not a positive whole number; using 30", s["keep_days"])
        s["keep_days"] = 30
    return s


def folder(s: dict) -> Path:
    p = Path(s["dir"])
    return p if p.is_absolute() else ROOT / p


def save(img: Image.Image, now: datetime, slot: int, codes: list, cfg: dict) -> Path | None:
    """Write the screen that was just shown and delete files past the keep period. Never raises."""
    s = settings(cfg)
    if not s["enabled"]:
        return None
    try:
        d = folder(s)
        d.mkdir(parents=True, exist_ok=True)
        path = d / f"{now:%Y-%m-%d_%H%M}_slot{slot}_{'-'.join(codes)}.png"
        img.convert("RGB").save(path, optimize=True)
        prune(d, now.date(), s["keep_days"])
        return path
    except Exception as e:
        log.warning("screen archive failed: %s", e)
        return None


def prune(d: Path, today: date, keep_days: int) -> int:
    """Delete archive files dated more than `keep_days` days ago. Other files in the folder are left alone."""
    cutoff, gone = today - timedelta(days=keep_days), 0
    for f in d.glob("*.png"):
        m = _NAME.match(f.name)
        if m and date.fromisoformat(m.group(1)) < cutoff:
            f.unlink()
            gone += 1
    return gone


def entries(d: Path) -> list:
    """[(date, 'HHMM', slot, [codes], path)], newest first."""
    out = []
    for f in d.glob("*.png"):
        m = _NAME.match(f.name)
        if m:
            out.append((date.fromisoformat(m.group(1)), m.group(2), int(m.group(3)), m.group(4).split("-") if m.group(4) else [], f))
    return sorted(out, key=lambda e: (e[0], e[1]), reverse=True)


def sheet(d: Path, day: date, cols: int = 2) -> Image.Image | None:
    from .preview import contact_sheet
    items = [(f"{t[:2]}:{t[2:]}  slot {slot}  {' '.join(codes)}", Image.open(p).convert("RGB"))
             for dd, t, slot, codes, p in reversed(entries(d)) if dd == day]
    return contact_sheet(items, cols) if items else None


def main() -> None:
    from .config import load_config
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("day", nargs="?", help="YYYY-MM-DD: make a contact sheet of that day")
    ap.add_argument("out", nargs="?", type=Path, help="where to write the sheet (default sheet_<day>.png)")
    a = ap.parse_args()
    d = folder(settings(load_config()))
    if a.day:
        img = sheet(d, date.fromisoformat(a.day))
        if img is None:
            raise SystemExit(f"nothing archived for {a.day} in {d}")
        out = a.out or Path(f"sheet_{a.day}.png")
        img.save(out)
        print("wrote", out)
        return
    es = entries(d)
    if not es:
        print(f"Nothing archived yet in {d}")
        return
    size = sum(e[4].stat().st_size for e in es) / 1_000_000
    print(f"{len(es)} screens, {size:.1f} MB, {es[-1][0]} to {es[0][0]} ({d})\n")
    last = None
    for day, t, slot, codes, _ in es:
        if day != last:
            print(day.strftime("%a %b %-d"))
            last = day
        print(f"  {t[:2]}:{t[2:]}  slot {slot:2}  {' '.join(codes)}")


if __name__ == "__main__":
    main()
