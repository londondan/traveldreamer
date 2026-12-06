"""Tag icons (R6): 28x28 black-on-transparent PNGs in assets/icons/<tag>.png. Missing icon -> None.

Built from the Tabler SVGs in assets/icons/svg/ by `python -m traveldreamer.icons_build`: every pixel is fully
black or fully transparent (the panel has no greys).
"""
from __future__ import annotations

from functools import lru_cache

from PIL import Image

from .config import ROOT

ICON_DIR = ROOT / "assets" / "icons"
ICON_SIZE = 28


@lru_cache(maxsize=None)
def load(tag: str, size: int = ICON_SIZE):
    p = ICON_DIR / f"{tag}.png"
    if not tag or not p.exists():
        return None
    im = Image.open(p).convert("RGBA")
    if im.size != (size, size):                      # another size was asked for: resize, then back to hard edges
        im = im.resize((size, size), Image.LANCZOS)
        im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
    return im
