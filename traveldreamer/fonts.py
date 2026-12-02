"""Font loading (R6). Bundled OFL fonts first, then system fonts, then Pillow's built-in font.

Drop the files listed in assets/fonts/README.md into assets/fonts/ and they are used automatically.
"""
from __future__ import annotations

import logging
from functools import lru_cache

from PIL import ImageFont

from .config import ROOT

log = logging.getLogger(__name__)
FONT_DIR = ROOT / "assets" / "fonts"

# role -> candidates (path, ttc index). First one that opens wins.
_SYS = "/System/Library/Fonts/HelveticaNeue.ttc"
_DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"
CANDIDATES = {
    "display": [(FONT_DIR / "BigShouldersDisplay-Bold.ttf", 0), (_SYS, 1), (_DEJAVU.format("-Bold"), 0)],
    "bold": [(FONT_DIR / "Archivo-Bold.ttf", 0), (_SYS, 1), (_DEJAVU.format("-Bold"), 0)],
    "body": [(FONT_DIR / "Archivo-Regular.ttf", 0), (_SYS, 0), (_DEJAVU.format(""), 0)],
}


@lru_cache(maxsize=None)
def get(role: str, size: int):
    for path, idx in CANDIDATES[role]:
        try:
            return ImageFont.truetype(str(path), size, index=idx)
        except OSError:
            continue
    log.warning("no TrueType font found for role %s; using Pillow's built-in font", role)
    try:
        return ImageFont.load_default(size)   # Pillow >= 10.1
    except TypeError:
        return ImageFont.load_default()


def bundled() -> bool:
    return all((FONT_DIR / n).exists() for n in
               ("BigShouldersDisplay-Bold.ttf", "Archivo-Regular.ttf", "Archivo-Bold.ttf"))


def fit(role: str, text: str, size: int, maxw: int, min_size: int | None = None):
    """Largest font <= size where the text fits maxw (never below min_size); ellipsise if still too wide."""
    min_size = min_size or max(10, int(size * 0.6))
    s = size
    while s > min_size and get(role, s).getlength(text) > maxw:
        s -= 1
    f = get(role, s)
    while f.getlength(text) > maxw and len(text) > 3:
        text = text[:-2].rstrip() + "…"
    return f, text
