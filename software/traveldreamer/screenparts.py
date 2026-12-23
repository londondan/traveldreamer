"""The kit the screen-print city pictures are built from (screencities.py).

A Poster is a striped sky with layers painted over it back to front. p("black") starts a new one-colour layer and
returns its Shape; every part below draws into a Shape, so the same part can be any of the six colours.
Parts stand on a base line: (x, y) is usually the bottom centre, and k scales the part.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

from .palette import PAL
from .screenprint import H, W, Shape, _curve, _ripples, _sky, _stars

# name -> (upper colour, lower colour, where the stripes start and end)
SKIES = {"sunset": ("red", "yellow", 40, 92), "dawn": ("yellow", "white", 36, 100), "day": ("blue", "white", 52, 108),
         "night": ("black", "blue", 30, 100), "coral": ("red", "white", 36, 100), "dusk": ("blue", "red", 36, 100),
         "noon": ("blue", "yellow", 48, 108)}


class Poster:
    def __init__(self, sky: str, seed: int = 1):
        top, bottom, start, end = SKIES[sky]
        self.img = _sky(PAL[top], PAL[bottom], start, end)
        self.seed = seed
        self._layers = []
        if sky == "night":
            _stars(self.img, seed, 34, 80)

    def __call__(self, colour: str) -> Shape:
        s = Shape()
        self._layers.append((s, PAL[colour]))
        return s

    def orb(self, x, y, r, colour="white"):
        self(colour).disc(x, y, r)

    def water(self, y=134, colour="blue"):
        self(colour).rect(0, y, W, H)

    def ripples(self, cx, colour="white", y=139, spread=40):
        self.flush()
        _ripples(self.img, PAL[colour], y, cx, spread, self.seed + int(cx))

    def flush(self):
        for s, c in self._layers:
            s.paint(self.img, c)
        self._layers = []

    def done(self) -> Image.Image:
        self.flush()
        return self.img


# ---- land ----
def ground(s, y=146, amp=3, seed=1, step=32):
    r = random.Random(seed)
    s.poly([(x, y + r.uniform(-amp, amp)) for x in range(0, W + step, step)] + [(W, H), (0, H)])


def hills(s, y=120, amp=12, period=44, phase=0.0):
    s.poly([(x, y + amp * math.sin(x / period + phase)) for x in range(0, W + 6, 6)] + [(W, H), (0, H)])


def peak(s, x, top, half, base=136, rough=5, seed=1):
    """One jagged mountain. Returns its outline points so snow can be laid on it."""
    r = random.Random(seed + x)
    left = [(x - half + half * i / 5, base - (base - top) * i / 5 + (r.uniform(-rough, rough) if 0 < i < 5 else 0))
            for i in range(6)]
    right = [(x + half * i / 5, top + (base - top) * i / 5 + (r.uniform(-rough, rough) if 0 < i < 5 else 0))
             for i in range(1, 6)]
    s.poly(left + right)


def snowcap(s, x, top, half, base=136, depth=22):
    w = half * depth / (base - top)
    s.poly([(x, top - 1), (x + w, top + depth), (x + w * .5, top + depth - 6), (x + w * .15, top + depth + 5),
            (x - w * .3, top + depth - 5), (x - w * .65, top + depth + 2), (x - w, top + depth)])


def mountain(p, x, top, half, colour="blue", base=136, snow=True, depth=22):
    peak(p(colour), x, top, half, base, 3)
    if snow:
        snowcap(p("white"), x, top, half, base, depth)


def volcano(p, x, top, half, colour="black", base=136, snow=True, smoke=False):
    w = half * .14
    p(colour).poly([(x - half, base), (x - half * .55, base - (base - top) * .38), (x - w, top), (x - w * .3, top + 4),
                    (x + w * .4, top - 1), (x + w, top + 1), (x + half * .55, base - (base - top) * .38),
                    (x + half, base)])
    if snow:
        p("white").poly([(x - w, top), (x - w * .3, top + 4), (x + w * .4, top - 1), (x + w, top + 1),
                         (x + w * 2.4, top + 20), (x + w * 1.2, top + 15), (x + w * .5, top + 27), (x - w * .4, top + 14),
                         (x - w * 1.3, top + 23), (x - w * 2.3, top + 18)])
    if smoke:
        s = p("white")
        for dx, dy, r in ((2, -9, 6), (11, -17, 8), (24, -22, 9), (38, -23, 7)):
            s.disc(x + dx, top + dy, r)


def mesa(s, x0, x1, top, base=136, seed=1):
    r = random.Random(seed)
    s.poly([(x0 - 34, base), (x0 - 16, base - 20), (x0 - 8, top + 12), (x0, top)]
           + [(x, top + r.uniform(-2, 2)) for x in range(int(x0) + 14, int(x1), 14)]
           + [(x1, top), (x1 + 8, top + 14), (x1 + 16, base - 22), (x1 + 34, base)])


def dunes(p, back="red", front="black", y=132):
    p(back).poly([(0, y), (60, y - 24), (120, y - 2), (196, y - 30), (270, y - 6), (318, y - 16), (318, H), (0, H)],
                 curve=False)
    p(front).poly([(0, H), (0, y + 14), (70, y + 2), (150, y + 22), (230, y + 8), (318, y + 24), (318, H)])


def karst(s, x, top, w, base=138):
    """A steep limestone island."""
    s.poly([(x - w, base), (x - w, base), (x - w * .8, (top + base) / 2), (x - w * .55, top + 12), (x - w * .1, top),
            (x + w * .5, top + 8), (x + w * .75, (top + base) / 2 - 6), (x + w, base), (x + w, base)], curve=True)


def terraces(p, colours=("green", "black"), y=116):
    for i in range(6):
        hills(p(colours[i % 2]), y + i * 10, 7, 40, i * .7)


def rows(p, y=124, colour="green", gap="black", vx=190):
    """Planted rows running to a point, for vineyards and tea."""
    p(gap).rect(0, y, W, H)
    s = p(colour)
    for i in range(-9, 10):
        s.poly([(vx + i * 4, y), (vx + i * 4 + 2, y), (vx + i * 46 + 24, H), (vx + i * 46, H)])


# ---- plants ----
def palm(s, x, y, h=60, lean=6, k=1.0):
    tx, ty = x + lean, y - h
    s.line([(x, y), (x + lean * .2, y - h * .5), (tx, ty)], 3.6 * k)
    for dx, dy in ((-26, 8), (-20, -10), (-4, -17), (15, -13), (27, 4), (10, 13), (-11, 14)):
        mx, my = tx + dx * .55 * k, ty + (dy * .55 - 7) * k
        s.poly([(tx, ty), (mx, my), (tx + dx * k, ty + dy * k), (mx + k, my + 7 * k)], curve=True)


def pine(s, x, y, h=40):
    w = h * .28
    for i in range(3):
        base = y - h * .14 - i * h * .24
        s.poly([(x - w * (1 - i * .22), base), (x, base - h * .42), (x + w * (1 - i * .22), base)])
    s.rect(x - 1.5, y - h * .16, x + 1.5, y)


def forest(s, x0, x1, y, h=34, gap=13, seed=1):
    r = random.Random(seed)
    for x in range(int(x0), int(x1), gap):
        pine(s, x + r.randint(-3, 3), y + r.randint(-2, 4), h * r.uniform(.7, 1.15))


def cypress(s, x, y, h=36):
    s.poly([(x, y - h), (x + h * .13, y - h * .5), (x + h * .08, y), (x - h * .08, y), (x - h * .13, y - h * .5)],
           curve=True)


def tree(s, x, y, r=12):
    s.rect(x - 2, y - r, x + 2, y)
    for dx, dy, k in ((0, -r * 1.9, 1), (-r * .8, -r * 1.3, .75), (r * .8, -r * 1.3, .75)):
        s.disc(x + dx, y + dy, r * k)


def saguaro(s, x, y, h=56):
    w = h * .14
    s.line([(x, y), (x, y - h)], w)
    for side, at, up in ((-1, .42, .34), (1, .56, .3)):
        ex = x + side * h * .26
        s.line([(x, y - h * at), (ex, y - h * at), (ex, y - h * (at + up))], w * .72)


def joshua(s, x, y, h=52):
    for a, b in (((x, y), (x, y - h * .45)), ((x, y - h * .45), (x - h * .28, y - h * .72)),
                 ((x, y - h * .45), (x + h * .2, y - h * .8)), ((x - h * .14, y - h * .59), (x - h * .08, y - h * .92))):
        s.line([a, b], 3)
    for cx, cy in ((x - h * .28, y - h * .72), (x + h * .2, y - h * .8), (x - h * .08, y - h * .92)):
        for i in range(9):
            a = math.pi * 2 * i / 9
            s.line([(cx, cy), (cx + math.cos(a) * h * .14, cy + math.sin(a) * h * .14)], 1.6)


def blooms(s, x0, x1, y0, y1, n=40, r=3, seed=1):
    g = random.Random(seed)
    for _ in range(n):
        s.disc(g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(r * .6, r * 1.3))


# ---- buildings ----
def block(s, x, w, top, base=146):
    s.rect(x, top, x + w, base)


def skyline(p, colour="black", lights="yellow", x0=0, x1=W, lo=96, hi=128, base=146, seed=1):
    r = random.Random(seed)
    s = p(colour)
    lit = p(lights) if lights else None
    x = x0
    while x < x1:
        w, top = r.randint(14, 28), r.randint(lo, hi)
        s.rect(x, top, x + w, H)
        if r.random() < .3:
            s.rect(x + w / 2 - 1, top - 9, x + w / 2 + 1, top)
        if lit:
            for wy in range(top + 5, base - 4, 9):
                for wx in range(x + 3, x + w - 3, 6):
                    if r.random() < .3:
                        lit.rect(wx, wy, wx + 2.5, wy + 4)
        x += w + 2


def old_town(p, walls=("red", "yellow", "white"), roof="black", window="black", x0=0, x1=W, y=146, h=(22, 36),
             seed=1, step=False):
    """A terrace of gabled houses, each its own colour."""
    r = random.Random(seed)
    shapes = {c: p(c) for c in walls}
    roofs, panes = p(roof), p(window)
    x, i, gap = x0, 0, 0 if set(walls) == {"black"} else 1      # no slits of sky through a black row
    while x < x1:
        w, tall = r.randint(20, 28), r.randint(*h)
        shapes[walls[i % len(walls)]].rect(x, y - tall, x + w - gap, H)
        if step:
            for j in range(3):
                roofs.rect(x + j * w / 7, y - tall - 5 * (j + 1), x + w - 1 - j * w / 7, y - tall - 5 * j)
        else:
            roofs.poly([(x - 1, y - tall), (x + w / 2, y - tall - 12), (x + w, y - tall)])
        for wy in range(int(y - tall + 4), int(y - 6), 10):
            for wx in (x + 4, x + w - 9):
                panes.rect(wx, wy, wx + 4, wy + 6)
        x, i = x + w, i + 1


def flat_town(p, colour="white", window="blue", x0=0, x1=W, y=146, h=(14, 30), seed=1, domes=None):
    """Flat-roofed houses stacked close, with a few domes if a colour is given."""
    r = random.Random(seed)
    s, panes = p(colour), p(window)
    cap = p(domes) if domes else None
    x = x0
    while x < x1:
        w, tall = r.randint(18, 30), r.randint(*h)
        s.rect(x, y - tall, x + w - 2, H)
        panes.arch(x + 4, y - tall + 6, x + 9, y - tall + 15, v=255)
        if w > 23:
            panes.rect(x + w - 11, y - tall + 6, x + w - 7, y - tall + 12)
        if cap is not None and r.random() < .35:
            cap.ell(x + 3, y - tall - 9, x + w - 5, y - tall + 9)
            panes.rect(x + 3, y - tall + 2, x + w - 5, y - tall + 4)
        x += w


def dome(s, x, y, r, finial=True):
    s.d.pieslice([(x - r) * 4, (y - r) * 4, (x + r) * 4, (y + r) * 4], 180, 360, fill=255)
    if finial:
        s.line([(x, y - r - 7), (x, y - r + 1)], 2)
        s.disc(x, y - r - 7, 2)


def onion(s, x, y, r):
    s.poly([(x - r * .7, y), (x - r, y - r * .7), (x - r * .6, y - r * 1.3), (x, y - r * 1.9), (x, y - r * 1.9),
            (x + r * .6, y - r * 1.3), (x + r, y - r * .7), (x + r * .7, y)], curve=True)
    s.line([(x, y - r * 2.4), (x, y - r * 1.7)], 1.8)


def minaret(s, x, y, h, w=8):
    s.rect(x - w / 2, y - h * .82, x + w / 2, y)
    s.rect(x - w * .8, y - h * .66, x + w * .8, y - h * .62)
    s.rect(x - w * .3, y - h * .9, x + w * .3, y - h * .82)
    s.poly([(x - w * .5, y - h * .9), (x, y - h), (x + w * .5, y - h * .9)])


def square_tower(s, x, y, h, w=20, cap="pyramid"):
    s.rect(x - w / 2, y - h, x + w / 2, y)
    if cap == "pyramid":
        s.poly([(x - w / 2 - 2, y - h), (x, y - h - w * .9), (x + w / 2 + 2, y - h)])
    elif cap == "crenel":
        for i in range(4):
            s.rect(x - w / 2 + i * w / 3.5, y - h - 6, x - w / 2 + i * w / 3.5 + w / 8, y - h)
    elif cap == "tiers":
        s.rect(x - w * .35, y - h - w * .6, x + w * .35, y - h)
        s.rect(x - w * .22, y - h - w, x + w * .22, y - h - w * .6)
        dome(s, x, y - h - w, w * .22)


def spire(s, x, y, h, w=18):
    s.rect(x - w / 2, y - h * .55, x + w / 2, y)
    s.poly([(x - w / 2 - 1, y - h * .55), (x, y - h), (x + w / 2 + 1, y - h * .55)])


def clock_tower(p, x, y, h, colour="black", face="yellow", w=18):
    s = p(colour)
    square_tower(s, x, y, h * .78, w, "none")
    s.rect(x - w * .65, y - h * .78, x + w * .65, y - h * .72)
    spire(s, x, y - h * .78, h * .25, w * .9)
    p(face).disc(x, y - h * .66, w * .33)
    hands = p(colour)
    hands.line([(x, y - h * .66), (x, y - h * .66 - w * .25)], 1.6)
    hands.line([(x, y - h * .66), (x + w * .2, y - h * .66)], 1.6)


def castle(s, x, y, w=110, h=40, towers=True):
    s.rect(x - w / 2, y - h, x + w / 2, y)
    for i in range(int(w // 10)):
        s.rect(x - w / 2 + i * 10, y - h - 6, x - w / 2 + i * 10 + 6, y - h)
    if towers:
        for dx, th in ((-w / 2, 1.5), (-w * .12, 2.0), (w / 2, 1.35)):
            s.rect(x + dx - 9, y - h * th, x + dx + 9, y)
            for i in range(3):
                s.rect(x + dx - 9 + i * 7, y - h * th - 5, x + dx - 9 + i * 7 + 4, y - h * th)


def wall(s, pts, h=14, tooth=6):
    """A crenellated wall following the points."""
    s.poly(list(pts) + [(x, y + h) for x, y in reversed(pts)])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // (tooth * 2)))
        for i in range(n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            s.rect(x, y - 4, x + tooth, y + 3)


def arches(s, x0, x1, y0, y1, n, v=0):
    step = (x1 - x0) / n
    for i in range(n):
        s.arch(x0 + i * step + step * .18, y0, x0 + (i + 1) * step - step * .18, y1, v)


def tier_roof(s, x, y, w, h=10):
    """A tiled roof with upturned eaves; y is the eave line."""
    s.poly([(x - w / 2 - 7, y - 5), (x - w / 2 + 4, y), (x + w / 2 - 4, y), (x + w / 2 + 7, y - 5),
            (x + w * .3, y - h * .55), (x + w * .22, y - h), (x - w * .22, y - h), (x - w * .3, y - h * .55)])


def pagoda(p, x, y, tiers=4, w=70, colour="black", trim="red"):
    body, roof = p(trim), p(colour)
    step = 19
    for i in range(tiers):
        width, top = w * (1 - i * .15), y - i * step
        body.rect(x - width * .32, top - 11, x + width * .32, top)
        tier_roof(roof, x, top - 9, width, 11)
    roof.line([(x, y - tiers * step - 14), (x, y - tiers * step + 2)], 2.4)
    roof.disc(x, y - tiers * step - 14, 2.6)


def prang(s, x, y, h, w):
    """A tall rounded temple tower built in steps."""
    for i in range(7):
        k = 1 - (i / 7) ** 1.6 * .75
        s.rect(x - w / 2 * k, y - h * .86 * (i + 1) / 7, x + w / 2 * k, y - h * .86 * i / 7)
        s.rect(x - w / 2 * k - 2, y - h * .86 * (i + 1) / 7, x + w / 2 * k + 2, y - h * .86 * (i + 1) / 7 + 2)
    s.poly([(x - w * .16, y - h * .85), (x, y - h), (x + w * .16, y - h * .85)])


def gopuram(s, x, y, h, w):
    for i in range(7):
        k = 1 - i * .09
        t = y - h * (i + 1) / 8
        s.rect(x - w / 2 * k, t + 3, x + w / 2 * k, t + h / 8 + 1)
        s.rect(x - w / 2 * k - 3, t + 1, x + w / 2 * k + 3, t + 4)
    s.ell(x - w * .24, y - h, x + w * .24, y - h * .84)
    for dx in (-.16, 0, .16):
        s.line([(x + w * dx, y - h - 5), (x + w * dx, y - h + 2)], 2)


def columns(s, x, y, w=150, h=46, n=8, pediment=True):
    s.rect(x - w / 2 - 6, y - 6, x + w / 2 + 6, y)
    for i in range(n):
        cx = x - w / 2 + (w - 9) * i / (n - 1)
        s.rect(cx, y - h, cx + 9, y - 6)
    s.rect(x - w / 2 - 4, y - h - 9, x + w / 2 + 4, y - h)
    if pediment:
        s.poly([(x - w / 2 - 6, y - h - 9), (x, y - h - 30), (x + w / 2 + 6, y - h - 9)])


def lighthouse(p, x, y, h=78, colour="white", band="red"):
    s = p(colour)
    s.poly([(x - 12, y), (x - 7, y - h), (x + 7, y - h), (x + 12, y)])
    b = p(band)
    for f in (.22, .58):
        hw = 12 - 5 * f
        b.poly([(x - hw, y - h * f), (x - hw + 1, y - h * (f + .16)), (x + hw - 1, y - h * (f + .16)), (x + hw, y - h * f)])
    top = p("black")
    top.rect(x - 10, y - h - 3, x + 10, y - h)
    top.poly([(x - 8, y - h - 14), (x, y - h - 21), (x + 8, y - h - 14)])
    top.rect(x - 7, y - h - 14, x - 5, y - h - 3)
    top.rect(x + 5, y - h - 14, x + 7, y - h - 3)
    p("yellow").rect(x - 5, y - h - 13, x + 5, y - h - 3)


def windmill(p, x, y, h=44, colour="white", sail="black", turn=.4):
    p(colour).poly([(x - 14, y), (x - 10, y - h), (x + 10, y - h), (x + 14, y)])
    s = p(sail)
    s.poly([(x - 12, y - h), (x, y - h - 13), (x + 12, y - h)])
    hy = y - h - 2
    for i in range(6):
        a = turn + i * math.pi / 3
        ex, ey = x + math.cos(a) * 30, hy + math.sin(a) * 30
        s.line([(x, hy), (ex, ey)], 1.8)
        s.poly([(x + math.cos(a) * 9, hy + math.sin(a) * 9), (ex, ey), (x + math.cos(a + .36) * 25, hy + math.sin(a + .36) * 25)])


def suspension(p, colour, towers=(96, 224), deck=116, top=42, stone=False):
    s = p(colour)

    def cable(xa, ya, xb, yb, sag):
        pts = [(xa + (xb - xa) * t / 30, ya + (yb - ya) * t / 30 + sag * 4 * (t / 30) * (1 - t / 30))
               for t in range(31)]
        s.line(pts, 2.4)
        for x, y in pts[2:-1:3]:
            s.line([(x, y), (x, deck)], 1.3)

    cable(towers[0], top, towers[1], top, deck - top - 8)
    cable(-6, deck - 6, towers[0], top, 10)
    cable(towers[1], top, W + 6, deck - 6, 10)
    s.rect(0, deck, W, deck + 6)
    for x in towers:
        if stone:
            s.rect(x - 11, top - 4, x + 11, 150)
            s.arch(x - 5, top + 16, x + 5, deck - 6, v=0)
            s.rect(x - 14, top - 8, x + 14, top - 3)
        else:
            s.rect(x - 6, top - 6, x - 3, 150)
            s.rect(x + 3, top - 6, x + 6, 150)
            for y in range(int(top), deck, 22):
                s.rect(x - 6, y, x + 6, y + 4)


def stone_bridge(s, y=118, n=5, x0=0, x1=W, base=146):
    s.rect(x0, y, x1, base)
    s.rect(x0, y - 4, x1, y)
    arches(s, x0, x1, y + 9, base + 12, n)


def arch_bridge(s, x0, x1, deck, rise, legs=10):
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    top = [(x, deck + 6 + rise * ((x - mid) / half) ** 2) for x in range(int(x0), int(x1) + 1, 6)]
    s.line(top, 4)
    s.line([(x, y + 9) for x, y in top], 2.4)
    for x, y in top[::max(1, len(top) // legs)]:
        s.line([(x, deck), (x, y + 9)], 2)
    s.rect(0, deck - 3, W, deck + 2)


# ---- boats ----
def sailboat(p, x, y, k=1.0, sail="white", hull="black"):
    s = p(sail)
    s.poly([(x, y - 34 * k), (x, y - 5 * k), (x - 16 * k, y - 5 * k)])
    s.poly([(x + 3 * k, y - 27 * k), (x + 3 * k, y - 5 * k), (x + 15 * k, y - 5 * k)])
    p(hull).poly([(x - 20 * k, y - 3 * k), (x + 20 * k, y - 3 * k), (x + 12 * k, y + 5 * k), (x - 13 * k, y + 5 * k)])


def dhow(p, x, y, k=1.0, sail="white", hull="black"):
    p(sail).poly(_curve((x - 26 * k, y - 10 * k), (x - 12 * k, y - 30 * k), (x + 14 * k, y - 62 * k))
                 + _curve((x + 14 * k, y - 62 * k), (x + 16 * k, y - 34 * k), (x + 10 * k, y - 8 * k)))
    s = p(hull)
    s.line([(x + 4 * k, y - 46 * k), (x + 6 * k, y)], 2.2 * k)
    s.poly([(x - 36 * k, y - 9 * k), (x - 20 * k, y), (x + 14 * k, y), (x + 36 * k, y - 14 * k), (x + 30 * k, y + 4 * k),
            (x + 18 * k, y + 8 * k), (x - 20 * k, y + 8 * k)])


def junk(p, x, y, k=1.0, sail="red", hull="black"):
    s, ribs = p(sail), p(hull)
    for dx, h, w in ((-14, 46, 24), (16, 58, 28), (40, 32, 18)):
        x0 = x + dx * k
        s.poly([(x0 - w / 2 * k, y - 8 * k), (x0 - w * .4 * k, y - h * .8 * k), (x0 + w * .3 * k, y - h * k),
                (x0 + w / 2 * k, y - h * .5 * k), (x0 + w * .35 * k, y - 8 * k)])
        for i in range(1, 4):
            ribs.line([(x0 - w * .46 * k, y - h * .24 * i * k), (x0 + w * .45 * k, y - h * .24 * i * k - 4 * k)], 1.3)
    ribs.poly([(x - 34 * k, y - 10 * k), (x + 34 * k, y - 7 * k), (x + 54 * k, y - 16 * k), (x + 44 * k, y + 6 * k),
               (x - 22 * k, y + 6 * k)])


def longtail(p, x, y, k=1.0, colour="black", trim="red"):
    p(colour).poly([(x - 48 * k, y - 16 * k), (x - 30 * k, y - 3 * k), (x + 24 * k, y - 3 * k), (x + 40 * k, y - 8 * k),
                    (x + 30 * k, y + 5 * k), (x - 28 * k, y + 5 * k)])
    s = p(trim)
    s.poly([(x - 14 * k, y - 15 * k), (x + 16 * k, y - 15 * k), (x + 20 * k, y - 11 * k), (x - 18 * k, y - 11 * k)])
    for dx in (-13, 14):
        s.line([(x + dx * k, y - 12 * k), (x + dx * k, y - 3 * k)], 1.6)
    s.line([(x - 45 * k, y - 16 * k), (x - 44 * k, y - 8 * k)], 2.6)


def ferry(p, x, y, k=1.0, deck="white", hull="red", window="black"):
    d = p(deck)
    d.rect(x - 28 * k, y - 18 * k, x + 24 * k, y - 4 * k)
    d.rect(x - 16 * k, y - 27 * k, x + 12 * k, y - 18 * k)
    h = p(hull)
    h.poly([(x - 38 * k, y - 5 * k), (x + 38 * k, y - 5 * k), (x + 30 * k, y + 6 * k), (x - 30 * k, y + 6 * k)])
    h.rect(x - 6 * k, y - 35 * k, x + 2 * k, y - 27 * k)
    w = p(window)
    for i in range(6):
        w.rect(x + (-24 + i * 8) * k, y - 14 * k, x + (-20 + i * 8) * k, y - 9 * k)


def canoe(s, x, y, k=1.0, rower=True):
    s.poly([(x - 34 * k, y - 8 * k), (x - 22 * k, y), (x + 22 * k, y), (x + 34 * k, y - 8 * k), (x + 22 * k, y + 5 * k),
            (x - 22 * k, y + 5 * k)])
    if rower:
        s.disc(x, y - 19 * k, 3.6 * k)
        s.poly([(x - 4 * k, y - 15 * k), (x + 4 * k, y - 15 * k), (x + 6 * k, y - 2 * k), (x - 6 * k, y - 2 * k)])
        s.line([(x - 2 * k, y - 11 * k), (x + 20 * k, y + 8 * k)], 1.8)


# ---- living things and small objects ----
def person(s, x, y, k=1.0):
    s.disc(x, y - 27 * k, 4 * k)
    s.poly([(x - 4 * k, y - 23 * k), (x + 4 * k, y - 23 * k), (x + 5 * k, y - 10 * k), (x - 5 * k, y - 10 * k)])
    for dx in (-3, 3):
        s.line([(x + dx * .5 * k, y - 11 * k), (x + dx * k, y)], 2.6 * k)


def elephant(s, x, y, k=1.0):
    """Facing right."""
    def at(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    s.poly(at([(-34, -32), (-30, -46), (-12, -54), (10, -52), (22, -56), (36, -54), (44, -44), (45, -32), (48, -16),
               (54, -6), (58, -10), (60, -6), (54, 1), (46, -4), (40, -20), (34, -28), (24, -24), (14, -22), (-26, -22)]),
           curve=True)
    for a in (-30, -17, 6, 19):
        s.poly(at([(a, -30), (a + 11, -30), (a + 10, 0), (a + 1, 0)]))
    s.line(at([(-32, -38), (-40, -20)]), 2 * k)
    ear = at([(18, -52), (10, -40), (16, -26), (28, -32), (30, -48)])
    s.line(ear + ear[:1], 1.4 * k, v=0)
    s.line(at([(40, -30), (50, -26)]), 2.2 * k)


def bison(s, x, y, k=1.0):
    def at(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    s.poly(at([(-30, -24), (-24, -32), (-6, -34), (8, -46), (22, -42), (30, -32), (38, -30), (40, -20), (34, -10),
               (24, -12), (14, -14), (-24, -14)]), curve=True)
    for a in (-26, -18, 8, 18):
        s.poly(at([(a, -18), (a + 6, -18), (a + 4, 0), (a + 1, 0)]))
    s.line(at([(-29, -24), (-34, -10)]), 2 * k)
    s.line(at([(32, -32), (36, -39), (33, -42)]), 2 * k)


def elk(s, x, y, k=1.0):
    def at(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    s.poly(at([(-24, -30), (-18, -36), (10, -34), (18, -48), (24, -54), (34, -48), (32, -45), (26, -46), (22, -34),
               (18, -22), (-20, -20)]), curve=True)
    for a, b in ((-20, -23), (-13, -18), (10, 9), (15, 18)):
        s.line(at([(a, -26), (b, 0)]), 3 * k)
    for tip in ((6, -74), (18, -78), (34, -70)):
        s.line(at([(23, -52), ((23 + tip[0]) / 2 - 4, -64), tip]), 2 * k)


def bird(s, x, y, k=1.0):
    s.line([(x - 9 * k, y - 3 * k), (x - 4 * k, y - 4 * k), (x, y), (x + 4 * k, y - 4 * k), (x + 9 * k, y - 3 * k)], 2 * k)


def flamingo(p, x, y, k=1.0, face=1):
    def at(pts):
        return [(x + face * a * k, y + b * k) for a, b in pts]
    s = p("red")
    s.poly(at([(-20, -34), (-8, -44), (8, -42), (14, -34), (4, -28), (-10, -28)]), curve=True)
    s.line(at([(9, -37), (19, -44), (16, -55), (11, -62), (18, -68), (24, -65)]), 4 * k)
    s.line(at([(-2, -30), (-4, -15), (-3, 0)]), 2 * k)
    s.line(at([(4, -30), (12, -20), (4, -16)]), 2 * k)
    s.disc(x + face * 23 * k, y - 65 * k, 4.6 * k)
    p("black").poly(at([(22, -68), (30, -64), (28, -57), (25, -63)]))


def llama(s, x, y, k=1.0):
    def at(pts):
        return [(x + a * k, y + b * k) for a, b in pts]
    s.poly(at([(-20, -30), (-14, -38), (8, -36), (12, -58), (13, -68), (15, -61), (19, -68), (21, -60), (30, -56),
               (30, -50), (22, -49), (21, -30), (16, -20), (-16, -20)]))
    for a in (-17, -10, 6, 13):
        s.rect(x + a * k, y - 24 * k, x + (a + 4) * k, y)
    s.line(at([(-19, -30), (-26, -24)]), 4 * k)


def penguin(p, x, y, k=1.0):
    b = p("black")
    b.ell(x - 13 * k, y - 46 * k, x + 13 * k, y - 4 * k)
    b.disc(x, y - 46 * k, 9 * k)
    b.line([(x - 11 * k, y - 32 * k), (x - 18 * k, y - 14 * k)], 5 * k)
    p("white").ell(x - 8 * k, y - 38 * k, x + 10 * k, y - 8 * k)
    o = p("yellow")
    o.poly([(x + 7 * k, y - 49 * k), (x + 19 * k, y - 45 * k), (x + 7 * k, y - 43 * k)])
    for dx in (-10, 2):
        o.rect(x + dx * k, y - 5 * k, x + (dx + 9) * k, y)
    p("white").disc(x + 3 * k, y - 49 * k, 2 * k)


def bicycle(s, x, y, k=1.0):
    for dx in (-22, 22):
        s.disc(x + dx * k, y - 16 * k, 16 * k)
        s.disc(x + dx * k, y - 16 * k, 13 * k, v=0)
        s.disc(x + dx * k, y - 16 * k, 2.5 * k)

    def at(a, b):
        return (x + a * k, y + b * k)
    for a, b in (((-22, -16), (-2, -15)), ((-2, -15), (-10, -36)), ((-10, -36), (14, -35)), ((-22, -16), (-10, -36)),
                 ((-2, -15), (14, -35)), ((14, -35), (22, -16)), ((14, -35), (12, -44)), ((12, -44), (19, -45)),
                 ((-10, -36), (-11, -41))):
        s.line([at(*a), at(*b)], 2.4 * k)
    s.line([at(-16, -41), at(-6, -41)], 3 * k)


def umbrella(p, x, y, k=1.0, a="red", b="white"):
    top = y - 46 * k
    for i in range(6):
        t0, t1 = math.pi + math.pi * i / 6, math.pi + math.pi * (i + 1) / 6
        s = p(a if i % 2 == 0 else b)
        s.poly([(x, top - 4 * k)] + [(x + math.cos(t) * 30 * k, top + 8 * k + math.sin(t) * 18 * k)
                                     for t in (t0, (t0 + t1) / 2, t1)])
    pole = p("black")
    pole.line([(x, top), (x + 5 * k, y)], 2.4 * k)


def balloon(p, x, y, r=15, a="red", b="yellow"):
    s = p(a)
    s.disc(x, y, r)
    s.poly([(x - r * .9, y + r * .45), (x + r * .9, y + r * .45), (x + r * .25, y + r * 1.5), (x - r * .25, y + r * 1.5)])
    p(b).ell(x - r * .42, y - r, x + r * .42, y + r * 1.2)
    k = p("black")
    k.rect(x - r * .28, y + r * 1.75, x + r * .28, y + r * 2.15)
    k.line([(x - r * .22, y + r * 1.45), (x - r * .22, y + r * 1.8)], 1.2)
    k.line([(x + r * .22, y + r * 1.45), (x + r * .22, y + r * 1.8)], 1.2)


def lantern(p, x, y, r=7, colour="red", cord="black"):
    c = p(cord)
    c.line([(x, y - r * 2.2), (x, y + r * 1.9)], 1.4)
    p(colour).ell(x - r, y - r, x + r, y + r)
    t = p("yellow")
    t.rect(x - r * .5, y - r - 1, x + r * .5, y - r + 2)
    t.rect(x - r * .5, y + r - 2, x + r * .5, y + r + 1)


def lanterns(p, x0, x1, y, sag=14, n=7, colours=("red",), cord="black"):
    pts = [(x0 + (x1 - x0) * t / 20, y + sag * 4 * (t / 20) * (1 - t / 20)) for t in range(21)]
    p(cord).line(pts, 1.4)
    for i in range(n):
        t = (i + .5) / n
        lantern(p, x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t) + 10, 6, colours[i % len(colours)], cord)


def cable_car(p, x0, y0, x1, y1, at=(.3, .7), colour="black", cab="red"):
    p(colour).line([(x0, y0), (x1, y1)], 1.8)
    for t in at:
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        p(colour).line([(x, y), (x, y + 7)], 1.8)
        c = p(cab)
        c.rect(x - 9, y + 7, x + 9, y + 20)
        p("white").rect(x - 6, y + 10, x + 6, y + 14)
