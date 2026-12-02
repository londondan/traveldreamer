"""Load config.toml (secrets come from the environment / .env, never from this file)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Window:
    name: str
    start: date
    end: date


def load_config(path: Path | None = None) -> dict:
    path = Path(path) if path else ROOT / "config.toml"
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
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
