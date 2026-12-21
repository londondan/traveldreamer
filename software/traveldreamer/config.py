"""Load config.toml (secrets come from the environment / .env, never from this file)."""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

ROOT = Path(__file__).resolve().parent.parent
log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Window:
    name: str
    start: date
    end: date


def _coerce(raw: str, like):
    """`raw` as the same kind of value as `like` (a bool, int, float or string already in config.toml)."""
    if isinstance(like, bool):
        if raw.lower() in ("1", "true", "yes", "on"):
            return True
        if raw.lower() in ("0", "false", "no", "off"):
            return False
        raise ValueError("expected true or false")
    if isinstance(like, (int, float, str)):
        return type(like)(raw)
    raise ValueError("only single values can be overridden")


def apply_env(cfg: dict) -> None:
    """Settings for this machine only, from the environment or .env: TD_<SECTION>__<KEY>=value, for example
    TD_DISPLAY__BACKEND=inky on the Pi. They override config.toml, so the tracked file stays identical on every
    machine and a deploy never trips over local edits. A bad name or value is logged and ignored, never fatal."""
    for name, raw in sorted(os.environ.items()):
        if not name.startswith("TD_") or "__" not in name:
            continue
        section, _, key = name[3:].lower().partition("__")
        table = cfg.get(section)
        if not isinstance(table, dict) or key not in table:
            log.warning("%s does not match a setting in config.toml; ignored", name)
            continue
        try:
            table[key] = _coerce(raw, table[key])
        except ValueError as e:
            log.warning("%s=%r ignored: %s", name, raw, e)


def load_config(path: Path | None = None) -> dict:
    load_env()                                       # TD_* overrides may live in .env
    path = Path(path) if path else ROOT / "config.toml"
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    apply_env(cfg)
    cfg["windows"] = [
        Window(w["name"], date.fromisoformat(w["start"]), date.fromisoformat(w["end"]))
        for w in cfg.get("windows", [])
    ]
    return cfg


def load_env(path: Path | None = None) -> None:
    """Minimal .env reader: KEY=VALUE lines, no overwrite of real environment."""
    path = Path(path) if path else ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())
