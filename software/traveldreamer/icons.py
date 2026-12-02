"""Tag icons (R6): 24x24 black-on-transparent PNGs in assets/icons/<tag>.png. Missing icon -> None."""
from __future__ import annotations

from functools import lru_cache

from PIL import Image

from .config import ROOT

ICON_DIR = ROOT / "assets" / "icons"


@lru_cache(maxsize=None)
def load(tag: str, size: int = 24):
    p = ICON_DIR / f"{tag}.png"
    if not tag or not p.exists():
        return None
    return Image.open(p).convert("RGBA").resize((size, size), Image.LANCZOS)
