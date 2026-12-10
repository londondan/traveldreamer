"""Poster scenes (V1 E4): a small picture per city, assembled from shared parts in the six panel colours.

Each destination has a one-line recipe in content/scenes.txt. Layers are drawn back to front: sky, sun,
land, town, foreground, then one signature object (the "hero"). Flat fills and no smoothing, so nothing
needs dithering (V0 R5), and no text is drawn into the picture. The same recipe always gives the same
pixels, so an unchanged screen is still skipped (R9).

    python -m traveldreamer.scene                      # contact sheet of every recipe: out/scenes.png
    python -m traveldreamer.scene sheet.png --panel    # as the real panel is likely to show it
"""
from __future__ import annotations

import argparse
import logging
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

from .config import ROOT
from .palette import PAL, quantize

log = logging.getLogger(__name__)
PATH = ROOT / "content" / "scenes.txt"
W, H = 318, 170                        # the width of the poster pane
GROUND = 142                           # top of the foreground strip
BLACK, WHITE, RED, YELLOW, GREEN, BLUE = (PAL[n] for n in ("black", "white", "red", "yellow", "green", "blue"))


def _poly(d, pts, fill, line=2):
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=BLACK, width=line)


def _box(d, x, y, w, h, fill, line=2):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=BLACK if line else None, width=line or 1)


def _disc(d, x, y, r, fill, line=0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=BLACK if line else None, width=line or 1)


# ---- land (far layer) ----
def _hills(d, rng, c):
    pts = [(x, 98 + 15 * math.sin(x / 48 + 1)) for x in range(0, W + 8, 8)]
    _poly(d, pts + [(W, H), (0, H)], c)


def _peaks(d, rng, c):
    _poly(d, [(0, 112), (60, 52), (104, 94), (160, 32), (222, 98), (262, 58), (W, 100), (W, H), (0, H)], c)
    for x, y in ((60, 52), (160, 32), (262, 58)):
        d.polygon([(x, y + 1), (x + 17, y + 19), (x + 6, y + 14), (x - 3, y + 21), (x - 15, y + 16)], fill=WHITE)


def _volcano(d, rng, c):
    _poly(d, [(20, GROUND), (140, 40), (178, 40), (300, GROUND)], c)
    d.polygon([(141, 42), (177, 42), (198, 60), (184, 56), (172, 69), (159, 58), (147, 68), (135, 58), (122, 57)],
              fill=WHITE)


def _mesa(d, rng, c):
    _poly(d, [(0, 124), (62, 112), (92, 60), (232, 56), (262, 102), (W, 112), (W, H), (0, H)], c)


def _dunes(d, rng, c):
    _poly(d, [(0, 112), (80, 90), (170, 118), (250, 94), (W, 108), (W, H), (0, H)], c)


# ---- town (middle layer) ----
def _houses(d, rng, roof):
    for x, y in [(14, 94), (46, 86), (216, 78), (250, 70), (284, 80)]:
        _box(d, x, y, 25, 34, WHITE)
        _poly(d, [(x - 3, y), (x + 12, y - 13), (x + 28, y)], roof)
        _box(d, x + 9, y + 12, 7, 10, BLACK)


def _gables(d, rng, roof):
    x = 8
    for colour in (RED, YELLOW, WHITE, RED, YELLOW):
        h = rng.randint(34, 52)
        _box(d, x, GROUND - 8 - h, 27, h + 8, colour)
        _poly(d, [(x - 2, GROUND - 8 - h), (x + 13, GROUND - 28 - h), (x + 29, GROUND - 8 - h)], roof)
        for yy in range(GROUND - h, GROUND - 12, 15):
            _box(d, x + 6, yy, 4, 6, BLACK)
            _box(d, x + 17, yy, 4, 6, BLACK)
        x += 31


def _towers(d, rng, c):
    x = 6
    while x < W - 20:
        w, h = rng.randint(18, 30), rng.randint(34, 86)
        _box(d, x, GROUND - h, w, h, c)
        for yy in range(GROUND + 6 - h, GROUND - 8, 11):
            for xx in range(x + 5, x + w - 4, 9):
                _box(d, xx, yy, 3, 4, YELLOW, line=0)
        x += w + 5


def _domes(d, rng, c):
    """Kept to the right-hand side so a large hero on the left does not hide them."""
    for x, w, h in [(214, 40, 34), (262, 48, 24)]:
        _box(d, x, GROUND - h, w, h, WHITE)
        d.pieslice([x + 6, GROUND - h - 17, x + w - 6, GROUND - h + 17], 180, 360, fill=c, outline=BLACK, width=2)
        _box(d, x + w // 2 - 4, GROUND - 14, 8, 14, BLACK)
    _box(d, 300, 62, 9, GROUND - 62, WHITE)
    _poly(d, [(298, 62), (304, 46), (311, 62)], c)


# ---- hero (one per city) ----
def _tram(d):
    d.line([(0, 150), (W, 126)], fill=BLACK, width=3)
    d.line([(150, 94), (168, 66)], fill=BLACK, width=2)
    _poly(d, [(80, 99), (190, 90), (193, 128), (83, 137)], YELLOW, 3)
    for i in range(4):
        _box(d, 91 + i * 24, 105 - i * 2, 15, 13, BLACK)
    d.line([(83, 128), (192, 119)], fill=RED, width=4)
    _disc(d, 103, 139, 7, BLACK)
    _disc(d, 171, 133, 7, BLACK)


def _torii(d):
    for x in (46, 100):
        _box(d, x, 74, 9, 76, RED)
    _poly(d, [(26, 68), (75, 60), (125, 68), (123, 79), (75, 72), (28, 79)], RED)
    _box(d, 38, 87, 76, 7, RED)


def _pyramids(d):
    for x, y, w in [(62, 66, 58), (146, 44, 72)]:
        _poly(d, [(x - w, GROUND + 4), (x, y), (x + w * 0.45, GROUND + 4)], YELLOW)
        _poly(d, [(x, y), (x + w * 0.45, GROUND + 4), (x + w, GROUND - 4)], RED)


def _palms(d):
    for bx, tx, ty in [(46, 70, 58), (284, 262, 76)]:
        d.line([(bx, 158), ((bx + tx) // 2 - 4, 108), (tx, ty)], fill=BLACK, width=8, joint="curve")
        for ex, ey in [(-42, 16), (-32, -18), (2, -30), (34, -16), (42, 18)]:
            _poly(d, [(tx, ty), (tx + ex * .5, ty + ey * .5 - 14), (tx + ex, ty + ey),
                      (tx + ex * .5, ty + ey * .5 + 5)], GREEN)


def _boat(d):
    d.line([(190, 80), (190, 146)], fill=BLACK, width=3)
    _poly(d, [(186, 82), (186, 137), (148, 137)], WHITE)
    _poly(d, [(194, 90), (194, 137), (222, 137)], RED)
    _poly(d, [(142, 141), (232, 141), (214, 158), (160, 158)], BLACK)


def _church(d):
    """Stepped basalt-column tower, as on Reykjavik's skyline."""
    for i, h in enumerate((28, 40, 52, 64, 78)):
        for x in (114 + i * 9, 204 - i * 9):
            _box(d, x, GROUND - h, 9, h, WHITE)
    _box(d, 159, 40, 18, GROUND - 40, WHITE)
    _poly(d, [(159, 40), (168, 22), (177, 40)], WHITE)
    _box(d, 163, GROUND - 20, 10, 20, BLACK)


def _temple(d):
    _poly(d, [(82, 62), (158, 36), (234, 62)], WHITE)
    _box(d, 80, 62, 156, 10, WHITE)
    for i in range(7):
        _box(d, 88 + i * 22, 72, 10, 38, WHITE)
    _box(d, 74, 110, 168, 8, WHITE)


def _llama(d):
    for x in (78, 92, 122, 136):
        _box(d, x, 126, 7, 30, WHITE)
    d.ellipse([70, 102, 150, 136], fill=WHITE, outline=BLACK, width=2)
    _poly(d, [(128, 112), (132, 66), (148, 66), (148, 118)], WHITE)
    _poly(d, [(132, 58), (166, 62), (166, 76), (132, 76)], WHITE)
    for x in (134, 144):
        _poly(d, [(x, 59), (x + 3, 42), (x + 8, 59)], WHITE)
    _disc(d, 150, 67, 2, BLACK)
    _box(d, 90, 101, 34, 16, RED)
    d.line([(92, 109), (122, 109)], fill=YELLOW, width=3)


def _penguin(d):
    for x, y, s in [(76, 84, 1.0), (130, 104, 0.7)]:
        w, h = 40 * s, 66 * s
        d.ellipse([x, y, x + w, y + h], fill=BLACK)
        d.ellipse([x + w * .2, y + h * .3, x + w * .8, y + h * .94], fill=WHITE)
        _disc(d, x + w * .62, y + h * .17, 4 * s, WHITE)
        _poly(d, [(x + w * .84, y + h * .16), (x + w * 1.22, y + h * .23), (x + w * .84, y + h * .3)], YELLOW)
        for fx in (x + w * .08, x + w * .55):
            _box(d, fx, y + h - 3, w * .36, 6 * s, YELLOW)


def _flamingo(d):
    for x, y, flip in [(80, 98, 1), (224, 112, -1)]:
        d.line([(x, y + 12), (x - 3 * flip, 160)], fill=BLACK, width=3)
        d.line([(x + 9 * flip, y + 12), (x + 17 * flip, 138), (x + 7 * flip, 146)], fill=BLACK, width=3)
        neck = [(x + 18 * flip, y), (x + 33 * flip, y - 12), (x + 22 * flip, y - 28), (x + 31 * flip, y - 40)]
        d.line(neck, fill=BLACK, width=10, joint="curve")
        d.line(neck, fill=RED, width=6, joint="curve")
        d.ellipse([x - 22, y - 14, x + 24, y + 14], fill=RED, outline=BLACK, width=2)
        hx, hy = x + 33 * flip, y - 42
        _disc(d, hx, hy, 7, RED, line=2)
        _poly(d, [(hx + 5 * flip, hy - 3), (hx + 13 * flip, hy + 2), (hx + 11 * flip, hy + 8),
                  (hx + 5 * flip, hy + 3)], YELLOW, 1)


_FRONT = dict(water=BLUE, grass=GREEN, sand=YELLOW)
LAND = dict(hills=_hills, peaks=_peaks, volcano=_volcano, mesa=_mesa, dunes=_dunes)
TOWN = dict(houses=_houses, gables=_gables, towers=_towers, domes=_domes)
HERO = dict(tram=_tram, torii=_torii, pyramids=_pyramids, palms=_palms, boat=_boat, church=_church,
            temple=_temple, llama=_llama, penguin=_penguin, flamingo=_flamingo)


def _front(d, kind):
    d.rectangle([0, GROUND, W, H], fill=_FRONT[kind])
    d.line([0, GROUND, W, GROUND], fill=BLACK, width=2)
    if kind == "water":
        for x, y, n in [(12, 150, 40), (92, 161, 52), (188, 148, 40), (250, 162, 54)]:
            d.line([x, y, x + n, y], fill=WHITE, width=3)


def parse_recipe(text: str) -> dict:
    """'sky=white sun=red,244,52,34 land=hills,green ...' -> dict. Raises ValueError on anything unknown."""
    r = {}
    for word in text.split():
        key, sep, value = word.partition("=")
        parts = value.split(",")
        if not sep or key in r:
            raise ValueError(f"bad or repeated setting {word!r}")
        if key == "sky" and len(parts) == 1 and value in PAL:
            r[key] = value
        elif key == "sun" and len(parts) == 4 and parts[0] in PAL:
            r[key] = (parts[0], int(parts[1]), int(parts[2]), int(parts[3]))
        elif key in ("land", "town") and len(parts) == 2 and parts[0] in (LAND if key == "land" else TOWN) \
                and parts[1] in PAL:
            r[key] = (parts[0], parts[1])
        elif (key == "front" and value in _FRONT) or (key == "hero" and value in HERO):
            r[key] = value
        else:
            raise ValueError(f"unknown setting {word!r}")
    missing = {"sky", "front", "hero"} - set(r)
    if missing:
        raise ValueError(f"missing {', '.join(sorted(missing))}")
    return r


def parse(text: str) -> dict:
    """airport code -> recipe. A bad line is logged and skipped: that city keeps the plain poster."""
    out = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        code, _, rest = line.partition(":")
        try:
            if len(code) != 3 or not code.isupper():
                raise ValueError("a line starts with a 3-letter airport code and a colon")
            out[code] = parse_recipe(rest)
        except ValueError as e:
            log.warning("scene line %d not understood (%s): %s", n, e, line)
    return out


@lru_cache(maxsize=None)
def load(path: Path = PATH) -> dict:
    return parse(path.read_text(encoding="utf-8")) if path.exists() else {}


def draw(code: str, recipe: dict) -> Image.Image:
    """The W x H picture for one destination, in panel colours only."""
    rng = random.Random(code)
    img = Image.new("RGB", (W, H), PAL[recipe["sky"]])
    d = ImageDraw.Draw(img)
    if "sun" in recipe:
        colour, x, y, r = recipe["sun"]
        _disc(d, x, y, r, PAL[colour])
    if "land" in recipe:
        LAND[recipe["land"][0]](d, rng, PAL[recipe["land"][1]])
    if "town" in recipe:
        TOWN[recipe["town"][0]](d, rng, PAL[recipe["town"][1]])
    _front(d, recipe["front"])
    HERO[recipe["hero"]](d)
    return img


def main() -> None:
    from . import content, preview
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dest", type=Path, nargs="?", default=Path("out/scenes.png"))
    ap.add_argument("--panel", action="store_true", help="show the colours as the real panel is likely to")
    a = ap.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    items = []
    for code, recipe in load().items():
        img = quantize(draw(code, recipe))
        items.append((f"{code} {content.names().get(code, '')}", preview.simulate(img) if a.panel else img))
    if not items:
        raise SystemExit(f"no recipes in {PATH}")
    a.dest.parent.mkdir(parents=True, exist_ok=True)
    preview.contact_sheet(items, cols=min(2, len(items))).save(a.dest)
    print("wrote", a.dest)


if __name__ == "__main__":
    main()
