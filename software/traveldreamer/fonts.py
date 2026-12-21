"""Font loading (R6). Bundled OFL fonts first, then system fonts, then Pillow's built-in font.

See assets/fonts/README.md for sources and licences.
"""
from __future__ import annotations

import json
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


@lru_cache(maxsize=None)
def _even() -> dict | None:
    """assets/fonts/even_sizes.json (made by `python -m traveldreamer.fontsizes`), or None when it does not apply:
    it describes the bundled fonts only, so system fallback fonts get every size."""
    path = FONT_DIR / "even_sizes.json"
    if not (bundled() and path.exists()):
        return None
    try:
        return json.loads(path.read_text())
    except ValueError:
        log.warning("%s is not valid JSON; using every font size", path)
        return None


def sizes(role: str, text: str = "") -> list[int] | None:
    """Sizes at which every stroke in this font comes out the same width on the panel, or None for 'any'.

    Text with digits needs the stricter list, because a digit's stem is hinted separately from a letter's."""
    table = (_even() or {}).get(role)
    return table["all" if any(c.isdigit() for c in text) else "letters"] if table else None


def snap(role: str, size: int, text: str = "") -> int:
    """The nearest even size to `size` (the larger one on a tie), or `size` itself when there is no table."""
    allowed = sizes(role, text)
    return min(allowed, key=lambda s: (abs(s - size), -s)) if allowed else size


def bundled() -> bool:
    return all((FONT_DIR / n).exists() for n in
               ("BigShouldersDisplay-Bold.ttf", "Archivo-Regular.ttf", "Archivo-Bold.ttf"))


def fit(role: str, text: str, size: int, maxw: int, min_size: int | None = None):
    """Largest font <= size where the text fits maxw (never below min_size); ellipsise if still too wide.

    With the bundled fonts only even sizes are tried (see sizes()): `size` is snapped to the nearest one, and the
    floor is the even size at or just under `min_size`. Only when the text still does not fit there are the sizes
    between that floor and `min_size` tried, uneven or not, before any text is cut."""
    min_size = min_size or max(10, int(size * 0.6))
    allowed = sizes(role, text)
    if allowed:
        top = snap(role, size, text)
        floor = max((a for a in allowed if a <= min_size), default=min_size)
        tries = sorted({top} | {a for a in allowed if floor <= a <= top}, reverse=True)
        f = get(role, tries[-1])
        for s in tries + list(range(tries[-1] - 1, min_size - 1, -1)):   # an uneven size beats cutting the text
            if get(role, s).getlength(text) <= maxw:
                f = get(role, s)
                break
    else:
        s = size
        while s > min_size and get(role, s).getlength(text) > maxw:
            s -= 1
        f = get(role, s)
    while f.getlength(text) > maxw and len(text) > 3:
        text = text[:-2].rstrip() + "…"
    return f, text
