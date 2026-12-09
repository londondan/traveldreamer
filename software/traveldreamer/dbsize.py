"""Keep an eye on the database size (V1 H7). Fares are kept forever (V0 A3), so the file only grows.

A warning in the log and one phone notice when the file reaches 80% of the limit (100 MB), and another at 100%.
At about 100 rows a day this is years away; the check is there so it is never a surprise.

    python -m traveldreamer.dbsize
"""
from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

log = logging.getLogger(__name__)
DEFAULTS = {"max_mb": 100, "warn_fraction": 0.80}


def megabytes(path) -> float:
    """Size of the database file plus its write-ahead files, in MB; 0 for an in-memory or missing database."""
    p = Path(str(path))
    if str(path) == ":memory:" or not p.exists():
        return 0.0
    return sum(f.stat().st_size for f in (p, Path(f"{p}-wal"), Path(f"{p}-shm")) if f.exists()) / 1_000_000


def check(conn, notifier, now: datetime, cfg: dict, size_mb: float | None = None) -> list:
    """Warn at 80% and 100% of the limit. Returns the levels that sent a phone notice this tick."""
    from .alerts import send_once
    st = {**DEFAULTS, **cfg.get("storage", {})}
    limit = st["max_mb"] if isinstance(st["max_mb"], (int, float)) and st["max_mb"] > 0 else DEFAULTS["max_mb"]
    frac = st["warn_fraction"] if isinstance(st["warn_fraction"], (int, float)) and 0 < st["warn_fraction"] < 1 \
        else DEFAULTS["warn_fraction"]
    mb = megabytes(cfg["storage"]["db_path"]) if size_mb is None else size_mb
    sent = []
    for name, at in (("warn", limit * frac), ("full", limit)):
        if mb >= at:
            log.warning("database is %.1f MB, %d%% of the %d MB limit", mb, round(100 * mb / limit), limit)
            if send_once(conn, notifier, f"db:{name}", now, "Travel Dreamer: database is getting large",
                         f"The database is {mb:.0f} MB of {limit} MB. Time to look at what is taking the space."):
                sent.append(name)
    return sent


def main() -> None:
    from .config import load_config
    cfg = load_config()
    mb = megabytes(cfg["storage"]["db_path"])
    limit = {**DEFAULTS, **cfg.get("storage", {})}["max_mb"]
    print(f"{cfg['storage']['db_path']}: {mb:.1f} MB of {limit} MB ({100 * mb / limit:.0f}%)")


if __name__ == "__main__":
    main()
