"""The 'far apart' rule (S5): distance floor plus a bearing gap that relaxes with distance."""
from __future__ import annotations

from dataclasses import dataclass

from .geo import bearing_gap, km


@dataclass(frozen=True)
class SpreadRule:
    min_km: float = 3500
    bearing_max: float = 60
    km_start: float = 2000
    km_per_deg: float = 60
    bearing_min: float = 0

    def required_gap(self, dist_km: float) -> float:
        return max(self.bearing_min,
                   min(self.bearing_max, self.bearing_max - (dist_km - self.km_start) / self.km_per_deg))

    def ok(self, p, q) -> bool:
        d = km(p.pos, q.pos)
        return d >= self.min_km and bearing_gap(p.brg, q.brg) >= self.required_gap(d)

    def distance_only(self) -> "SpreadRule":
        """Ladder step 3: keep the distance floor, drop the bearing requirement."""
        return SpreadRule(self.min_km, 0, 0, 1, 0)
