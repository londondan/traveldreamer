"""Poster scenes (V1 E4): a small picture per city, assembled from shared parts in the six panel colours.

Each destination has a one-line recipe in content/scenes.txt. Layers are drawn back to front: sky (with stars,
clouds or birds), sun, land, town, foreground, then one signature object (the "hero"). Flat fills and no
smoothing, so nothing needs dithering (V0 R5), and no text is drawn into the picture.

The recipe says what is in the picture; a random generator seeded with the airport code decides where things
go: the sun's place and size, the shape of the land, which houses stand where, how far the hero is nudged, and
whether the whole picture is mirrored. The same city always gets the same pixels, so an unchanged screen is
still skipped (R9), yet two cities with the same recipe do not look alike.

Every city has a hand-composed screen-print picture instead (screencities.py); the recipe is only used for a code
that has none.

    python -m traveldreamer.scene                      # contact sheet of every recipe: out/scenes.png
    python -m traveldreamer.scene sheet.png --panel    # as the real panel is likely to show it
    python -m traveldreamer.scene --only LIS,HND       # just some cities
    python -m traveldreamer.scene --start 0 --count 24 --cols 4
"""
from __future__ import annotations

import argparse
import logging
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from . import screencities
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
    base, amp, per, ph = rng.randint(92, 106), rng.randint(9, 20), rng.uniform(38, 60), rng.uniform(0, 6.3)
    pts = [(x, base + amp * math.sin(x / per + ph)) for x in range(0, W + 8, 8)]
    _poly(d, pts + [(W, H), (0, H)], c)


def _peaks(d, rng, c):
    n = rng.choice((2, 3, 3, 4))
    step = W / n
    pts, tips = [(0, rng.randint(100, 118))], []
    for i in range(n):
        if i:
            pts.append((int(step * i) + rng.randint(-8, 8), rng.randint(90, 110)))
        tip = (int(step * (i + .5)) + rng.randint(-18, 18), rng.randint(30, 66))
        pts.append(tip)
        tips.append(tip)
    pts += [(W, rng.randint(96, 112)), (W, H), (0, H)]
    _poly(d, pts, c)
    for x, y in tips:
        d.polygon([(x, y + 1), (x + 17, y + 19), (x + 6, y + 14), (x - 3, y + 21), (x - 15, y + 16)], fill=WHITE)


def _volcano(d, rng, c):
    cx, top, tw = rng.randint(130, 196), rng.randint(36, 52), rng.randint(14, 22)
    lx, rx = max(0, cx - rng.randint(120, 150)), min(W + 20, cx + rng.randint(120, 150))
    _poly(d, [(lx, GROUND), (cx - tw, top), (cx + tw, top), (rx, GROUND)], c)
    snow = [(-18, 2), (18, 2), (39, 20), (25, 16), (13, 29), (0, 18), (-12, 28), (-24, 18), (-37, 17)]
    d.polygon([(cx + dx * tw / 19, top + dy) for dx, dy in snow], fill=WHITE)


def _mesa(d, rng, c):
    x1 = rng.randint(66, 100)
    x2 = min(W - 40, x1 + rng.randint(120, 160))
    top = rng.randint(50, 68)
    _poly(d, [(0, rng.randint(118, 130)), (x1 - 30, rng.randint(108, 118)), (x1, top), (x2, top - rng.randint(0, 6)),
              (x2 + 30, rng.randint(98, 108)), (W, rng.randint(108, 118)), (W, H), (0, H)], c)


def _dunes(d, rng, c):
    n = rng.randint(4, 6)
    pts = [(int(W * i / (n - 1)), rng.randint(86, 122)) for i in range(n)]
    _poly(d, pts + [(W, H), (0, H)], c)


# ---- town (middle layer) ----
def _houses(d, rng, roof):
    xs, tries = [], 0
    while len(xs) < 5 and tries < 80:
        tries += 1
        x = rng.randint(6, W - 34)
        if all(abs(x - o) >= 30 for o in xs):
            xs.append(x)
    for x in sorted(xs):
        h = rng.randint(28, 38)
        y = rng.randint(112, 136) - h
        _box(d, x, y, 25, h, WHITE)
        _poly(d, [(x - 3, y), (x + 12, y - 13), (x + 28, y)], roof)
        _box(d, x + 9, y + h - 22, 7, 10, BLACK)


def _gables(d, rng, roof):
    colours = [RED, YELLOW, WHITE, RED, YELLOW]
    rng.shuffle(colours)
    x = 8 + rng.randint(0, 6)
    for colour in colours:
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
    for x, w, h in [(214, 40, rng.randint(30, 38)), (262, 48, rng.randint(20, 28))]:
        _box(d, x, GROUND - h, w, h, WHITE)
        d.pieslice([x + 6, GROUND - h - 17, x + w - 6, GROUND - h + 17], 180, 360, fill=c, outline=BLACK, width=2)
        _box(d, x + w // 2 - 4, GROUND - 14, 8, 14, BLACK)
    top = rng.randint(54, 68)
    _box(d, 300, top, 9, GROUND - top, WHITE)
    _poly(d, [(298, top), (304, top - 16), (311, top)], c)


# ---- hero (one per city) ----
def _tram(d, rng=None):
    d.line([(0, 150), (W, 126)], fill=BLACK, width=3)
    d.line([(150, 94), (168, 66)], fill=BLACK, width=2)
    _poly(d, [(80, 99), (190, 90), (193, 128), (83, 137)], YELLOW, 3)
    for i in range(4):
        _box(d, 91 + i * 24, 105 - i * 2, 15, 13, BLACK)
    d.line([(83, 128), (192, 119)], fill=RED, width=4)
    _disc(d, 103, 139, 7, BLACK)
    _disc(d, 171, 133, 7, BLACK)


def _torii(d, rng=None):
    for x in (46, 100):
        _box(d, x, 74, 9, 76, RED)
    _poly(d, [(26, 68), (75, 60), (125, 68), (123, 79), (75, 72), (28, 79)], RED)
    _box(d, 38, 87, 76, 7, RED)


def _pyramids(d, rng=None):
    for x, y, w in [(62, 66, 58), (146, 44, 72)]:
        _poly(d, [(x - w, GROUND + 4), (x, y), (x + w * 0.45, GROUND + 4)], YELLOW)
        _poly(d, [(x, y), (x + w * 0.45, GROUND + 4), (x + w, GROUND - 4)], RED)


def _palms(d, rng=None):
    for bx, tx, ty in [(46, 70, 58), (284, 262, 76)]:
        d.line([(bx, 158), ((bx + tx) // 2 - 4, 108), (tx, ty)], fill=BLACK, width=8, joint="curve")
        for ex, ey in [(-42, 16), (-32, -18), (2, -30), (34, -16), (42, 18)]:
            _poly(d, [(tx, ty), (tx + ex * .5, ty + ey * .5 - 14), (tx + ex, ty + ey),
                      (tx + ex * .5, ty + ey * .5 + 5)], GREEN)


def _boat(d, rng=None):
    d.line([(190, 80), (190, 146)], fill=BLACK, width=3)
    _poly(d, [(186, 82), (186, 137), (148, 137)], WHITE)
    _poly(d, [(194, 90), (194, 137), (222, 137)], RED)
    _poly(d, [(142, 141), (232, 141), (214, 158), (160, 158)], BLACK)


def _church(d, rng=None):
    """Stepped basalt-column tower, as on Reykjavik's skyline."""
    for i, h in enumerate((28, 40, 52, 64, 78)):
        for x in (114 + i * 9, 204 - i * 9):
            _box(d, x, GROUND - h, 9, h, WHITE)
    _box(d, 159, 40, 18, GROUND - 40, WHITE)
    _poly(d, [(159, 40), (168, 22), (177, 40)], WHITE)
    _box(d, 163, GROUND - 20, 10, 20, BLACK)


def _temple(d, rng=None):
    _poly(d, [(82, 62), (158, 36), (234, 62)], WHITE)
    _box(d, 80, 62, 156, 10, WHITE)
    for i in range(7):
        _box(d, 88 + i * 22, 72, 10, 38, WHITE)
    _box(d, 74, 110, 168, 8, WHITE)


def _llama(d, rng=None):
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


def _penguin(d, rng=None):
    for x, y, s in [(76, 84, 1.0), (130, 104, 0.7)]:
        w, h = 40 * s, 66 * s
        d.ellipse([x, y, x + w, y + h], fill=BLACK)
        d.ellipse([x + w * .2, y + h * .3, x + w * .8, y + h * .94], fill=WHITE)
        _disc(d, x + w * .62, y + h * .17, 4 * s, WHITE)
        _poly(d, [(x + w * .84, y + h * .16), (x + w * 1.22, y + h * .23), (x + w * .84, y + h * .3)], YELLOW)
        for fx in (x + w * .08, x + w * .55):
            _box(d, fx, y + h - 3, w * .36, 6 * s, YELLOW)


def _flamingo(d, rng=None):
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


def _castle(d, rng=None):
    for x in range(100, 218, 16):
        _box(d, x, 82, 10, 10, WHITE)
    _box(d, 96, 90, 126, 54, WHITE)
    _box(d, 138, 46, 44, 98, WHITE)
    _poly(d, [(134, 46), (160, 14), (186, 46)], RED)
    d.line([(160, 14), (160, 2)], fill=BLACK, width=2)
    _poly(d, [(160, 2), (176, 7), (160, 12)], YELLOW, 1)
    _box(d, 154, 62, 12, 18, BLACK)
    for x in (66, 216):
        _box(d, x, 58, 36, 86, WHITE)
        _poly(d, [(x - 4, 58), (x + 18, 28), (x + 40, 58)], RED)
        _box(d, x + 13, 76, 10, 16, BLACK)
    _box(d, 148, 114, 24, 30, BLACK)
    d.pieslice([148, 102, 172, 126], 180, 360, fill=BLACK)


def _cathedral(d, rng=None):
    _box(d, 100, 78, 118, 66, WHITE)
    _poly(d, [(106, 78), (159, 52), (212, 78)], WHITE)
    for x in (82, 196):
        _box(d, x, 52, 40, 92, WHITE)
        _poly(d, [(x - 3, 52), (x + 20, 6), (x + 43, 52)], WHITE)
        _box(d, x + 15, 66, 10, 24, BLACK)
    _disc(d, 159, 96, 12, RED, line=2)
    _box(d, 149, 118, 20, 26, BLACK)
    d.pieslice([149, 108, 169, 128], 180, 360, fill=BLACK)


def _mosque(d, rng=None):
    _box(d, 98, 98, 122, 46, WHITE)
    d.pieslice([116, 54, 202, 142], 180, 360, fill=BLUE, outline=BLACK, width=2)
    d.line([(159, 54), (159, 40)], fill=BLACK, width=2)
    _disc(d, 159, 36, 5, YELLOW, line=1)
    for x in (80, 224):
        _box(d, x, 52, 14, 92, WHITE)
        _poly(d, [(x - 3, 52), (x + 7, 26), (x + 17, 52)], RED)
        _box(d, x - 3, 72, 20, 5, BLACK)
    _box(d, 150, 118, 18, 26, BLACK)


def _pagoda(d, rng=None):
    cx = 159
    _box(d, cx - 54, 138, 108, 8, WHITE)
    for i in range(5):
        w = 96 - i * 14
        top = 138 - (i + 1) * 22
        _box(d, cx - w // 2 + 8, top + 10, w - 16, 14, RED)
        _box(d, cx - 5, top + 13 if i else top + 11, 10, 11 if i == 0 else 8, BLACK if i == 0 else YELLOW, line=1)
        _poly(d, [(cx - w // 2 - 8, top + 12), (cx - w // 2 + 4, top + 8), (cx - w // 4, top),
                  (cx + w // 4, top), (cx + w // 2 - 4, top + 8), (cx + w // 2 + 8, top + 12)], BLACK)
    d.line([(cx, 28), (cx, 10)], fill=BLACK, width=3)
    _disc(d, cx, 10, 4, YELLOW, line=1)


def _lighthouse(d, rng=None):
    _poly(d, [(159, 40), (30, 6), (30, 62)], YELLOW, 1)
    _poly(d, [(159, 40), (288, 6), (288, 62)], YELLOW, 1)
    _poly(d, [(106, 152), (130, 132), (188, 132), (214, 152)], BLACK)
    top, bot = 50, 134
    hw = lambda y: 11 + (y - top) * 11 / (bot - top)
    for i in range(4):
        y0, y1 = bot - (bot - top) * (i + 1) / 4, bot - (bot - top) * i / 4
        _poly(d, [(159 - hw(y0), y0), (159 + hw(y0), y0), (159 + hw(y1), y1), (159 - hw(y1), y1)],
              RED if i % 2 else WHITE)
    _box(d, 143, 44, 32, 7, BLACK)
    _box(d, 149, 26, 20, 18, YELLOW)
    _poly(d, [(146, 26), (159, 8), (172, 26)], RED)
    _box(d, 154, 118, 10, 16, BLACK)


def _windmill(d, rng=None):
    _poly(d, [(130, 144), (146, 76), (172, 76), (188, 144)], WHITE)
    _poly(d, [(142, 76), (159, 54), (176, 76)], RED)
    _box(d, 153, 120, 12, 24, BLACK)
    hx, hy = 159, 70
    a0 = rng.uniform(10, 80) if rng else 30
    for k in range(4):
        a = math.radians(a0 + 90 * k)
        ux, uy, px, py = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        L = 62
        _poly(d, [(hx + ux * 12 + px * 2, hy + uy * 12 + py * 2), (hx + ux * L + px * 2, hy + uy * L + py * 2),
                  (hx + ux * L + px * 13, hy + uy * L + py * 13), (hx + ux * 12 + px * 13, hy + uy * 12 + py * 13)],
              WHITE, 2)
        d.line([(hx, hy), (hx + ux * L, hy + uy * L)], fill=BLACK, width=3)
    _disc(d, hx, hy, 5, BLACK)


def _bridge(d, rng=None):
    tx0, tx1, deck = 74, 244, 118

    def cable(xa, ya, xb, yb, sag):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((xa + (xb - xa) * t, ya + (yb - ya) * t + sag * 4 * t * (1 - t)))
        d.line(pts, fill=RED, width=3)
        for x, y in pts[1:-1:2]:
            d.line([(x, y), (x, deck)], fill=BLACK, width=1)
    cable(tx0, 50, tx1, 50, 44)
    cable(0, 104, tx0, 50, 4)
    cable(tx1, 50, W, 104, 4)
    _box(d, -4, deck, W + 8, 8, RED)
    for x in (tx0, tx1):
        _box(d, x - 6, 44, 12, 102, RED)
        _box(d, x - 6, 66, 12, 5, BLACK)
        _box(d, x - 6, 92, 12, 5, BLACK)


def _needle(d, rng=None):
    _poly(d, [(152, 64), (166, 64), (169, 100), (178, 144), (140, 144), (149, 100)], RED)
    d.line([(159, 6), (159, 38)], fill=BLACK, width=3)
    _poly(d, [(150, 46), (168, 46), (164, 38), (154, 38)], RED)
    d.ellipse([130, 46, 188, 68], fill=WHITE, outline=BLACK, width=2)
    _box(d, 140, 54, 38, 5, YELLOW, line=1)


def _eiffel(d, rng=None):
    xl = lambda y: 112 + (144 - y) * 0.404
    xr = lambda y: 206 - (144 - y) * 0.404
    d.line([(159, 4), (154, 40)], fill=BLACK, width=3)
    d.line([(159, 4), (164, 40)], fill=BLACK, width=3)
    for ya, yb in ((144, 104), (104, 70), (70, 40)):
        d.line([(xl(ya), ya), (xr(yb), yb)], fill=BLACK, width=2)
        d.line([(xr(ya), ya), (xl(yb), yb)], fill=BLACK, width=2)
    d.line([(112, 144), (154, 40)], fill=BLACK, width=5)
    d.line([(206, 144), (164, 40)], fill=BLACK, width=5)
    d.arc([130, 114, 188, 172], 180, 360, fill=BLACK, width=3)
    for y in (104, 70):
        _box(d, xl(y) - 4, y - 3, xr(y) - xl(y) + 8, 7, BLACK)


def _saguaro(d, cx, base, s):
    t = 22 * s
    for sign in (-1, 1):
        if sign < 0:
            x0, x1 = cx - 40 * s, cx - t / 3
        else:
            x0, x1 = cx + t / 3, cx + 40 * s
        d.rounded_rectangle([x0, base - 62 * s, x1, base - 46 * s], radius=int(7 * s), fill=GREEN, outline=BLACK, width=2)
        vx0, vx1 = (x0, x0 + 15 * s) if sign < 0 else (x1 - 15 * s, x1)
        d.rounded_rectangle([vx0, base - 84 * s, vx1, base - 46 * s], radius=int(7 * s), fill=GREEN, outline=BLACK, width=2)
    d.rounded_rectangle([cx - t / 2, base - 98 * s, cx + t / 2, base], radius=int(t / 2), fill=GREEN, outline=BLACK, width=2)


def _cactus(d, rng=None):
    r = rng or random.Random(0)
    _saguaro(d, 150 + r.randint(-18, 18), 148, 1.0)
    _saguaro(d, 238 + r.randint(-10, 14), 150, .62)
    if r.random() < .6:
        _saguaro(d, 66 + r.randint(-10, 10), 150, .5)


def _camel(d, rng=None):
    for x in (106, 122, 166, 182):
        _box(d, x, 118, 9, 34, YELLOW)
    d.ellipse([122, 60, 170, 104], fill=YELLOW, outline=BLACK, width=2)
    d.ellipse([92, 88, 202, 130], fill=YELLOW, outline=BLACK, width=2)
    d.ellipse([125, 76, 167, 104], fill=YELLOW)
    _box(d, 126, 94, 40, 18, RED)
    d.line([(96, 100), (86, 134)], fill=BLACK, width=3)
    _poly(d, [(184, 104), (192, 66), (200, 40), (214, 40), (208, 70), (204, 112)], YELLOW)
    _poly(d, [(200, 32), (236, 40), (236, 52), (206, 52), (198, 46)], YELLOW)
    _disc(d, 212, 38, 2, BLACK)
    d.line([(204, 30), (204, 24)], fill=BLACK, width=2)


def _giraffe(d, rng=None):
    for x in (100, 112, 158, 170):
        _box(d, x, 112, 8, 38, YELLOW)
    d.ellipse([94, 84, 180, 120], fill=YELLOW, outline=BLACK, width=2)
    _poly(d, [(156, 92), (172, 28), (188, 32), (182, 98)], YELLOW)
    _poly(d, [(170, 18), (204, 24), (204, 36), (174, 40)], YELLOW)
    for x in (176, 186):
        d.line([(x, 18), (x - 1, 8)], fill=BLACK, width=2)
        _disc(d, x - 1, 7, 3, BLACK)
    _disc(d, 194, 26, 2, BLACK)
    for x, y in ((112, 96), (130, 104), (148, 94), (164, 104), (176, 62), (180, 82), (172, 46)):
        _disc(d, x, y, 4, BLACK)


def _elephant(d, rng=None):
    for x in (102, 128, 162, 188):
        _box(d, x, 116, 16, 34, WHITE)
    d.ellipse([86, 68, 206, 134], fill=WHITE, outline=BLACK, width=2)
    d.ellipse([176, 62, 226, 114], fill=WHITE, outline=BLACK, width=2)
    _poly(d, [(214, 96), (232, 126), (226, 148), (214, 144), (220, 128), (206, 106)], WHITE)
    d.ellipse([164, 70, 192, 112], fill=WHITE, outline=BLACK, width=2)
    _poly(d, [(206, 104), (226, 112), (212, 118)], YELLOW, 1)
    _disc(d, 208, 80, 2, BLACK)
    d.line([(88, 92), (80, 124)], fill=BLACK, width=3)


def _aurora(d, rng):
    for base, th in ((rng.randint(10, 22), 26), (rng.randint(44, 56), 14)):
        ph = rng.uniform(0, 6)
        top = [(x, base + 9 * math.sin(x / 38 + ph) + 5 * math.sin(x / 15 + 2 * ph)) for x in range(0, W + 6, 6)]
        d.polygon(top + [(x, y + th) for x, y in reversed(top)], fill=GREEN)


_aurora.sky = True                       # drawn behind the land, with the sun


def _gondola(d, rng=None):
    _poly(d, [(76, 126), (88, 146), (214, 146), (238, 120), (242, 124), (226, 152), (90, 152), (74, 132)], BLACK)
    _poly(d, [(238, 112), (246, 112), (248, 128), (240, 126)], BLACK, 1)
    _box(d, 192, 92, 14, 32, WHITE)
    for y in (100, 110, 120):
        d.line([(192, y), (206, y)], fill=RED, width=3)
    _disc(d, 199, 84, 7, WHITE, line=2)
    _box(d, 191, 74, 16, 5, YELLOW, line=1)
    d.line([(206, 98), (224, 160)], fill=BLACK, width=3)


def _umbrella(d, rng=None):
    for i in range(6):
        d.pieslice([100, 30, 220, 150], 180 + 30 * i, 210 + 30 * i, fill=RED if i % 2 else WHITE, outline=BLACK, width=2)
    d.line([(160, 90), (150, 152)], fill=BLACK, width=4)
    _box(d, 188, 130, 58, 12, BLUE)
    _box(d, 196, 122, 14, 8, YELLOW)


def _pines(d, rng=None):
    r = rng or random.Random(1)
    xs, tries = [], 0
    while len(xs) < 4 and tries < 80:
        tries += 1
        x = r.randint(30, W - 30)
        if all(abs(x - o) >= 50 for o in xs):
            xs.append(x)
    for cx in sorted(xs):
        h = r.randint(70, 104)
        base = r.randint(140, 150)
        _box(d, cx - 4, base - 10, 8, 16, BLACK)
        for k in range(3):
            y1 = base - 10 - k * h / 4
            w = (30 - k * 7) * h / 90
            _poly(d, [(cx - w, y1), (cx, y1 - h / 2.4), (cx + w, y1)], GREEN)


def _bicycle(d, rng=None):
    for x in (116, 204):
        d.ellipse([x - 26, 94, x + 26, 146], outline=BLACK, width=3)
        _disc(d, x, 120, 3, BLACK)
    for a, b in (((116, 120), (150, 122)), ((150, 122), (136, 84)), ((136, 84), (186, 86)), ((116, 120), (136, 84)),
                 ((150, 122), (186, 86)), ((186, 86), (204, 120))):
        d.line([a, b], fill=RED, width=4)
    _box(d, 128, 78, 18, 5, BLACK)
    d.line([(186, 86), (184, 70), (198, 68)], fill=BLACK, width=3)
    _box(d, 192, 78, 30, 20, YELLOW)
    d.line([(207, 78), (207, 98)], fill=BLACK, width=1)


def _redeemer(d, rng=None):
    _poly(d, [(64, 148), (116, 96), (202, 96), (256, 148)], GREEN)
    _box(d, 146, 88, 26, 12, WHITE)
    _poly(d, [(150, 36), (168, 36), (174, 90), (144, 90)], WHITE)
    _box(d, 96, 36, 126, 12, WHITE)
    _disc(d, 159, 24, 10, WHITE, line=2)


_FRONT = dict(water=BLUE, grass=GREEN, sand=YELLOW, snow=WHITE)
LAND = dict(hills=_hills, peaks=_peaks, volcano=_volcano, mesa=_mesa, dunes=_dunes)
TOWN = dict(houses=_houses, gables=_gables, towers=_towers, domes=_domes)
HERO = dict(tram=_tram, torii=_torii, pyramids=_pyramids, palms=_palms, boat=_boat, church=_church,
            temple=_temple, llama=_llama, penguin=_penguin, flamingo=_flamingo,
            castle=_castle, cathedral=_cathedral, mosque=_mosque, pagoda=_pagoda, lighthouse=_lighthouse,
            windmill=_windmill, bridge=_bridge, needle=_needle, eiffel=_eiffel, cactus=_cactus, camel=_camel,
            giraffe=_giraffe, elephant=_elephant, aurora=_aurora, gondola=_gondola, umbrella=_umbrella,
            pines=_pines, bicycle=_bicycle, redeemer=_redeemer)
WIDE = {"bridge", "aurora"}              # spans the whole picture, so it is not nudged sideways


def _front(d, kind, rng=None):
    d.rectangle([0, GROUND, W, H], fill=_FRONT[kind])
    d.line([0, GROUND, W, GROUND], fill=BLACK, width=2)
    if kind in ("water", "snow"):
        rng = rng or random.Random(0)
        for y, (lo, hi) in ((150, (4, 60)), (161, (80, 150)), (149, (170, 230)), (162, (230, 270))):
            x, n = rng.randint(lo, hi), rng.randint(36, 56)
            d.line([x, y, x + n, y], fill=WHITE if kind == "water" else BLUE, width=3)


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
        elif key == "sun" and len(parts) == 1 and value in PAL:
            r[key] = (value, None, None, None)               # the code picks where and how big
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


def _rng(code: str, part: str) -> random.Random:
    return random.Random(f"{code}:{part}")             # a string seed gives the same numbers on every run


def _cloud(d, x, y, k, outline):
    parts = [(x, y + 8 * k, x + 60 * k, y + 26 * k), (x + 10 * k, y, x + 36 * k, y + 22 * k),
             (x + 26 * k, y + 4 * k, x + 52 * k, y + 24 * k)]
    if outline:
        for x0, y0, x1, y1 in parts:
            d.ellipse([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=BLACK)
    for box in parts:
        d.ellipse(box, fill=WHITE)


def _sky_extras(d, rng, sky):
    """Stars on a night sky, clouds on a day sky, and a few birds. Kept clear of the number badge at the top left."""
    night = sky == "blue"
    if night:
        for _ in range(rng.randint(10, 16)):
            x, y = rng.randint(6, W - 8), rng.randint(6, 90)
            if x > 54 or y > 54:
                s = rng.choice((1, 1, 2))
                d.rectangle([x, y, x + s, y + s], fill=WHITE)
    else:
        for _ in range(rng.choice((0, 1, 1, 2))):
            _cloud(d, rng.randint(58, 230), rng.randint(14, 50), rng.choice((.8, 1, 1.2)), sky != "yellow")
    for _ in range(rng.choice((0, 0, 1, 2, 3))):
        x, y = rng.randint(62, 250), rng.randint(26, 74)
        c = WHITE if night else BLACK
        d.line([(x, y), (x + 5, y + 4), (x + 10, y), (x + 15, y + 4), (x + 20, y)], fill=c, width=2)


def draw(code: str, recipe: dict) -> Image.Image:
    """The W x H picture for one destination, in panel colours only."""
    if code in screencities.CITIES:                     # hand-composed; the recipe is not used
        return screencities.draw(code)
    flip = _rng(code, "flip").random() < .5
    img = Image.new("RGB", (W, H), PAL[recipe["sky"]])
    d = ImageDraw.Draw(img)
    _sky_extras(d, _rng(code, "sky"), recipe["sky"])
    hero = HERO[recipe["hero"]]
    if getattr(hero, "sky", False):
        hero(d, _rng(code, "hero"))
    if "sun" in recipe:
        colour, x, y, r = recipe["sun"]
        if x is None:                                  # random, and clear of the number badge in the corner
            sr = _rng(code, "sun")
            r = sr.randint(16, 40)
            x, y = sr.randint(max(96, r + 56), W - r - 8), sr.randint(r + 6, 78)
        _disc(d, W - x if flip else x, y, r, PAL[colour])
    rng = _rng(code, "land")
    if "land" in recipe:
        LAND[recipe["land"][0]](d, rng, PAL[recipe["land"][1]])
    if "town" in recipe:
        TOWN[recipe["town"][0]](d, _rng(code, "town"), PAL[recipe["town"][1]])
    _front(d, recipe["front"], _rng(code, "front"))
    if not getattr(hero, "sky", False):
        hr = _rng(code, "hero")
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hero(ImageDraw.Draw(layer), hr)
        dx = 0 if recipe["hero"] in WIDE else hr.randint(-16, 16)
        img.paste(layer, (dx, 0), layer)
    return ImageOps.mirror(img) if flip else img


def main() -> None:
    from . import content, preview
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dest", type=Path, nargs="?", default=Path("out/scenes.png"))
    ap.add_argument("--panel", action="store_true", help="show the colours as the real panel is likely to")
    ap.add_argument("--only", help="comma-separated airport codes, for example LIS,HND")
    ap.add_argument("--start", type=int, default=0, help="first recipe to show (0 is the first in the file)")
    ap.add_argument("--count", type=int, help="how many recipes to show")
    ap.add_argument("--cols", type=int, default=2, help="pictures per row")
    a = ap.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    chosen = list(load().items())
    if a.only:
        wanted = a.only.upper().split(",")
        chosen = [(c, r) for c, r in chosen if c in wanted]
    chosen = chosen[a.start:a.start + a.count if a.count else None]
    items = []
    for code, recipe in chosen:
        img = quantize(draw(code, recipe))
        items.append((f"{code} {content.names().get(code, '')}", preview.simulate(img) if a.panel else img))
    if not items:
        raise SystemExit(f"no recipes to show in {PATH}")
    a.dest.parent.mkdir(parents=True, exist_ok=True)
    preview.contact_sheet(items, cols=min(a.cols, len(items))).save(a.dest)
    print("wrote", a.dest)


if __name__ == "__main__":
    main()
