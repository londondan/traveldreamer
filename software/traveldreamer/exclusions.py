"""Never-show list (S2). Never relaxed by the fallback ladder."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config import ROOT


@dataclass(frozen=True)
class Exclusions:
    countries: frozenset = frozenset()
    airports: frozenset = frozenset()

    @classmethod
    def load(cls, path: Path | None = None) -> "Exclusions":
        cfg = json.loads(Path(path or ROOT / "config" / "excluded_countries.json").read_text())
        countries = set(cfg["level4"]) | set(cfg.get("aliases", {})) | set(cfg.get("always_exclude", []))
        airports = set(cfg.get("mexico_level4_states", {}).get("airports", []))
        return cls(frozenset(countries), frozenset(airports))

    def blocks(self, d) -> bool:
        return d.country in self.countries or d.code in self.airports
