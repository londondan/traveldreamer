"""One screen-print picture per city, composed from screenparts from what the city is known for.

Each function returns the finished W x H image. CITIES also holds the ten drawn first, in screenprint.py.
"""
from __future__ import annotations

import math

from PIL import Image

from . import screenprint
from .screenparts import *  # noqa: F403 - the whole kit is the vocabulary of this file
from .screenprint import H, W, _acacia, _camel, _giraffe

CITIES = dict(screenprint.CITIES)


def city(code, sky):
    def wrap(fn):
        def draw():
            p = Poster(sky, seed=sum(map(ord, code)))
            fn(p)
            return p.done()
        CITIES[code] = draw
        return fn
    return wrap


def draw(code: str) -> Image.Image:
    return CITIES[code]()


# ---- Africa ----
@city("ADD", "sunset")
def _(p):
    p.orb(236, 80, 36)
    hills(p("red"), 112, 12, 40, 1)
    hills(p("green"), 134, 8, 55, 3)
    g = p("black")                                     # the coffee pot and cups on a tray
    g.ell(62, 92, 118, 148)
    g.poly([(82, 98), (84, 62), (78, 54), (102, 54), (96, 62), (98, 98)])
    g.line([(106, 106), (138, 80)], 6)
    g.line([(86, 72), (58, 80), (64, 108)], 5)
    g.rect(0, 148, W, H)
    for x in (156, 184):
        g.poly([(x - 9, 134), (x + 9, 134), (x + 5, 148), (x - 5, 148)])
    s = p("white")
    for x in (156, 184, 138):
        y = 128 if x != 138 else 74
        s.line([(x, y), (x + 4, y - 8), (x - 3, y - 17), (x + 2, y - 26)], 2.2)


@city("ACC", "noon")
def _(p):
    p.orb(226, 60, 24, "red")
    p.water(124)
    p.ripples(226, y=129, spread=30)
    ground(p("yellow"), 148, 3)
    g = p("black")
    palm(g, 40, 162, 92, 16, 1.2)
    palm(g, 80, 164, 66, 14)
    palm(g, 292, 162, 80, -16)
    canoe(g, 168, 140, 1.3)
    canoe(g, 236, 150, 1.0, rower=False)


@city("MRU", "dawn")
def _(p):
    p.orb(84, 70, 24, "red")
    p("green").poly([(150, 136), (184, 112), (208, 66), (220, 56), (240, 60), (252, 50), (268, 64), (282, 108),
                     (318, 126), (318, 136)])
    p.water(132)
    p("white").rect(0, 152, W, H)
    p.ripples(96, y=136, spread=60)
    g = p("black")
    palm(g, 40, 170, 92, 20, 1.15)
    palm(g, 14, 170, 62, -4)
    sailboat(p, 132, 144, .9, "red")


@city("CMN", "coral")
def _(p):
    p.orb(84, 84, 34, "yellow")
    g = p("black")                                     # Hassan II mosque on the sea
    square_tower(g, 206, 140, 108, 28, "tiers")
    g.rect(226, 104, 292, 140)
    tier_roof(g, 259, 106, 66, 16)
    g.rect(150, 116, 194, 140)
    tier_roof(g, 172, 118, 44, 12)
    a = p("yellow")
    arches(a, 228, 290, 116, 136, 4, v=255)
    arches(a, 152, 192, 122, 138, 3, v=255)
    a.arch(202, 62, 210, 82, v=255)
    p("green").rect(192, 44, 220, 49)
    p.water(138)
    p.ripples(206, y=143, spread=50)
    p.ripples(84, "yellow", y=143, spread=30)


@city("RAK", "sunset")
def _(p):
    p.orb(84, 84, 30)
    mountain(p, 74, 74, 90, "red", depth=16)
    mountain(p, 162, 90, 70, "red", depth=12)
    g = p("black")
    square_tower(g, 232, 150, 96, 30, "tiers")
    a = p("yellow")
    a.arch(227, 68, 237, 86, v=255)
    a.arch(227, 98, 237, 116, v=255)
    flat_town(p, "black", "yellow", y=152, h=(10, 26), seed=4, domes="black")
    f = p("black")
    palm(f, 278, 150, 74, 6)
    palm(f, 40, 160, 56, -8)


@city("LOS", "night")
def _(p):
    p.orb(262, 46, 14)
    skyline(p, lo=72, hi=112, base=134, seed=6, x0=20, x1=170)
    s = p("white")                                     # the lagoon bridge and its pylon
    s.poly([(232, 134), (238, 40), (244, 40), (250, 134)])
    for i in range(1, 7):
        s.line([(240, 44 + i * 6), (240 - i * 22, 122)], 1.2)
        s.line([(242, 44 + i * 6), (242 + i * 13, 122)], 1.2)
    s.rect(96, 122, W, 126)
    p.water(134, "black")
    p.ripples(240, "white", y=138, spread=30)
    p.ripples(70, "yellow", y=138, spread=60)


@city("FNC", "day")
def _(p):
    p.orb(92, 68, 20, "yellow")
    p("green").poly([(112, 136), (156, 108), (174, 60), (192, 70), (214, 40), (232, 58), (250, 52), (282, 96),
                     (318, 104), (318, 136)])
    old_town(p, ("white",), "red", "black", 168, 318, 134, (10, 20), seed=3)
    p.water(134)
    p("black").poly([(0, H), (0, 116), (34, 110), (58, 118), (70, 138), (96, 150), (104, H)])
    lighthouse(p, 34, 112, 52)
    blooms(p("red"), 4, 66, 136, 164, 26, 3, seed=2)
    p.ripples(190, y=140, spread=70)


@city("KGL", "dawn")
def _(p):
    p.orb(232, 56, 24, "red")
    volcano(p, 86, 52, 96, "blue", base=130, snow=False)
    hills(p("blue"), 100, 13, 34, 2)                    # the thousand hills, layer on layer
    hills(p("green"), 112, 14, 42, 4.6)
    for x, y in ((150, 118), (170, 112), (192, 108), (214, 112), (236, 118), (182, 122), (204, 121)):
        p("white").rect(x, y, x + 13, y + 9)
        p("red").poly([(x - 2, y), (x + 6.5, y - 7), (x + 15, y)])
    hills(p("black"), 130, 9, 30, 0.4)
    hills(p("green"), 140, 9, 46, 2.6)
    bush, berry = p("black"), p("red")                  # coffee bushes
    for i, x in enumerate(range(8, 320, 30)):
        y = 160 + (i % 2) * 4
        for dx, dy, r in ((-8, 2, 8), (0, -5, 10), (8, 2, 8)):
            bush.disc(x + dx, y + dy, r)
        for dx, dy in ((-7, 0), (1, -8), (7, 3), (-1, 3)):
            berry.disc(x + dx, y + dy, 2)
    ground(p("black"), 166, 1)


@city("DSS", "sunset")
def _(p):
    p.orb(196, 90, 40)
    g = p("red")                                       # Goree island's old houses
    for x, w, top in ((12, 34, 112), (44, 30, 102), (72, 40, 116), (108, 24, 108)):
        g.rect(x, top, x + w, 130)
    g.poly([(0, 134), (30, 122), (130, 122), (158, 134)])
    arches(p("yellow"), 16, 130, 118, 130, 8, v=255)
    p.water(132)
    p.ripples(196, "yellow", y=138, spread=44)
    g = p("black")
    canoe(g, 236, 148, 1.3)
    canoe(g, 112, 160, .9)
    palm(g, 298, 140, 70, -12)


@city("CPT", "day")
def _(p):
    mesa(p("green"), 88, 224, 60, 128, seed=2)
    c = p("white")                                     # the cloud that lies on Table Mountain
    for x, y, w in ((88, 54, 60), (130, 51, 70), (178, 55, 48)):
        c.ell(x, y, x + w, y + 13)
    p.orb(272, 42, 17, "yellow")
    p.water(126)
    ground(p("yellow"), 142, 3)
    b = p("black")
    for x, y, rx in ((24, 148, 30), (72, 156, 22), (290, 150, 34)):
        b.ell(x - rx, y - 12, x + rx, y + 14)
    penguin(p, 120, 156, 1.05)
    penguin(p, 160, 160, .8)
    penguin(p, 232, 154, .95)
    p.ripples(180, y=130, spread=70)


@city("JNB", "sunset")
def _(p):
    p.orb(96, 90, 38)
    skyline(p, "red", None, 120, 318, 92, 126, seed=8)
    g = p("red")                                       # the Hillbrow tower
    g.rect(246, 30, 252, 140)
    g.rect(240, 36, 258, 50)
    g.rect(248, 14, 250, 30)
    ground(p("black"), 148, 2)
    n = p("black")
    _acacia(n, 66, 150, 1.0)
    _giraffe(n, 150, 152, .9)


@city("TFN", "noon")
def _(p):
    p.orb(64, 74, 20, "red")
    volcano(p, 206, 40, 150, "black", base=132)
    p.water(120)
    ground(p("black"), 150, 3)
    s = p("white")                                     # a whale breaching its spout
    s.line([(96, 134), (92, 112)], 2)
    for dx in (-10, 0, 10):
        s.line([(92, 112), (92 + dx, 102)], 2)
    b = p("black")
    b.poly([(58, 142), (72, 132), (100, 130), (122, 136), (132, 126), (130, 140), (140, 146), (122, 144), (100, 146),
            (70, 146)], curve=True)
    umbrella(p, 262, 162, .95)
    palm(p("black"), 302, 156, 66, -8)
    p.ripples(190, y=125, spread=50)


@city("DAR", "dawn")
def _(p):
    p.orb(238, 76, 28, "red")
    skyline(p, "blue", None, 0, 130, 90, 118, seed=12)
    p.water(130)
    p.ripples(238, "red", y=136, spread=36)
    dhow(p, 196, 146, 1.1, "red", "black")
    dhow(p, 82, 156, .75, "black")
    palm(p("black"), 300, 170, 76, -14)


@city("JRO", "dawn")
def _(p):
    p.orb(268, 48, 20, "red")
    p("blue").poly([(20, 134), (84, 100), (120, 62), (134, 56), (150, 58), (164, 54), (184, 56), (200, 66), (244, 104),
                    (306, 134)])
    p("white").poly([(120, 62), (134, 56), (150, 58), (164, 54), (184, 56), (200, 66), (206, 74), (194, 72), (188, 82),
                     (174, 68), (166, 80), (152, 68), (140, 78), (132, 66), (112, 72)])
    ground(p("green"), 130, 2)
    ground(p("black"), 150, 2, 4)
    g = p("black")
    elephant(g, 116, 152, .95)
    elephant(g, 182, 152, .55)
    _acacia(g, 272, 152, .8)


@city("ZNZ", "coral")
def _(p):
    p.orb(228, 90, 40, "yellow")
    flat_town(p, "black", "yellow", 0, 130, 134, (22, 46), seed=14)
    minaret(p("black"), 78, 134, 100, 9)
    p.water(132)
    p.ripples(228, "yellow", y=138, spread=44)
    dhow(p, 214, 144, 1.35, "red")
    dhow(p, 112, 158, .7, "black")


# ---- Middle East and Asia ----
@city("BAH", "sunset")
def _(p):
    p.orb(82, 80, 30)
    skyline(p, "red", None, 0, 100, 96, 120, seed=3)
    g = p("red")                                       # the twin sail towers
    for side, x in ((-1, 236), (1, 268)):
        g.poly([(x, 150), (x, 24), (x + side * 8, 44), (x + side * 20, 82), (x + side * 24, 150)])
    k = p("black")
    for y in (58, 84, 108):
        k.line([(236, y), (268, y)], 2)
    f = p("black")
    castle(f, 146, 144, 128, 24)
    arches(p("yellow"), 104, 188, 128, 142, 5, v=255)
    ground(p("black"), 142, 2)
    p.water(156)
    p.ripples(150, y=159, spread=80)


@city("PEK", "coral")
def _(p):
    p.orb(246, 56, 28, "yellow")
    hills(p("blue"), 100, 18, 30, 1)
    g = p("green")
    hills(g, 124, 22, 40, 4)
    w = p("black")
    pts = [(-6, 136), (40, 112), (86, 128), (138, 96), (176, 110), (216, 134), (262, 116), (324, 132)]
    wall(w, pts, 12)
    for x, y in ((40, 112), (138, 96), (262, 116)):
        square_tower(w, x, y + 10, 30, 24, "crenel")
    a = p("yellow")
    for x, y in ((40, 112), (138, 96), (262, 116)):
        a.arch(x - 4, y - 14, x + 4, y - 3, v=255)
    hills(p("black"), 160, 8, 34, 2)


@city("SHA", "night")
def _(p):
    skyline(p, lo=82, hi=120, base=134, seed=21, x0=0, x1=318)
    g = p("red")                                       # the Pearl tower
    g.line([(206, 134), (214, 30)], 4)
    g.line([(230, 134), (222, 30)], 4)
    g.line([(218, 134), (218, 6)], 3)
    g.disc(218, 98, 17)
    g.disc(218, 52, 11)
    g.disc(218, 25, 5)
    w = p("white")
    w.rect(202, 97, 234, 99)
    w.rect(208, 51, 228, 53)
    b = p("yellow")                                    # the bottle-opener and twisted towers
    b.poly([(266, 134), (270, 34), (290, 34), (294, 134)])
    b.poly([(273, 40), (287, 40), (284, 54), (276, 54)], v=0)
    p.water(134, "black")
    p.ripples(218, "red", y=138, spread=20)
    p.ripples(280, "yellow", y=138, spread=20)
    p.ripples(90, "white", y=138, spread=70)


@city("HKG", "dusk")
def _(p):
    p("black").poly([(0, 132), (0, 96), (46, 74), (86, 80), (130, 48), (170, 72), (214, 62), (258, 88), (318, 70),
                     (318, 132)])
    skyline(p, "blue", "yellow", 0, 318, 80, 118, 134, seed=31)
    g = p("blue")
    g.poly([(214, 132), (214, 46), (228, 34), (228, 132)])
    g.line([(222, 16), (222, 38)], 2)
    p.water(132, "black")
    p.ripples(110, "red", y=137, spread=80)
    junk(p, 204, 152, .9, "red", "white")


@city("BLR", "day")
def _(p):
    p.orb(84, 66, 18, "yellow")
    hills(p("green"), 118, 7, 46, 1)
    g = p("white")                                     # the Lalbagh glasshouse
    g.rect(92, 98, 244, 134)
    dome(g, 168, 98, 38)
    dome(g, 112, 100, 20, False)
    dome(g, 224, 100, 20, False)
    k = p("black")
    arches(k, 98, 238, 106, 134, 9, v=255)
    for a in (-24, -12, 0, 12, 24):
        k.line([(168, 62), (168 + a, 98)], 1.3)
    ground(p("green"), 136, 2)
    t = p("black")
    tree(t, 40, 156, 22)
    tree(t, 290, 156, 18)
    blooms(p("red"), 80, 260, 146, 166, 60, 3, seed=9)
    blooms(p("yellow"), 80, 260, 148, 168, 30, 2.5, seed=10)


@city("MAA", "dawn")
def _(p):
    p.orb(84, 82, 34, "red")
    p.water(128)
    p.ripples(84, "red", y=132, spread=32)
    ground(p("yellow"), 146, 3)
    gopuram(p("blue"), 224, 150, 126, 86)
    arches(p("yellow"), 210, 238, 126, 148, 1, v=255)
    a = p("white")
    for y in (46, 61, 76, 91, 106):
        a.rect(218, y, 230, y + 6)
    g = p("black")
    palm(g, 290, 162, 84, 8)
    canoe(g, 116, 154, 1.1, rower=False)
    person(g, 168, 162, 1.0)


@city("HYD", "sunset")
def _(p):
    p.orb(250, 62, 28)
    mesa(p("red"), 34, 72, 92, 140, seed=5)
    g = p("black")                                     # the Charminar
    g.rect(116, 86, 204, 146)
    g.rect(122, 74, 198, 86)
    for x in (112, 208):
        g.rect(x - 7, 42, x + 7, 146)
        for y in (62, 86):
            g.rect(x - 10, y, x + 10, y + 4)
        onion(g, x, 42, 9)
    for x in (138, 182):
        g.rect(x - 4, 56, x + 4, 76)
        onion(g, x, 58, 5)
    a = p("yellow")
    a.arch(140, 98, 180, 150, v=255)
    arches(a, 124, 196, 76, 84, 7, v=255)
    ground(p("black"), 146, 2)


@city("COK", "sunset")
def _(p):
    p.orb(200, 88, 42)
    palm_row = p("red")
    for x, h in ((12, 34), (34, 26), (284, 30), (306, 38)):
        palm(palm_row, x, 134, h, 4, .6)
    p.water(130)
    g = p("black")                                     # Chinese fishing nets
    g.line([(58, 140), (96, 46)], 4)
    g.line([(96, 46), (176, 66)], 3)
    g.line([(96, 46), (34, 98)], 2)
    for dx, dy in ((-34, 36), (0, 50), (30, 32)):
        g.line([(176, 66), (176 + dx, 66 + dy)], 1.6)
    g.line([(142, 102), (176, 116), (206, 98)], 1.6)
    for i in range(1, 6):
        g.line([(176, 66), (142 + i * 11, 104 + 8 * math.sin(i / 6 * math.pi))], 1)
    g.rect(40, 134, 92, 140)
    for x in (46, 66, 86):
        g.line([(x, 138), (x, 158)], 3)
    p.ripples(200, "yellow", y=138, spread=44)
    canoe(p("black"), 250, 154, 1.1)


@city("CCU", "dusk")
def _(p):
    p.orb(64, 78, 18)
    g = p("white")                                     # the Victoria Memorial
    g.rect(84, 104, 236, 138)
    g.rect(128, 82, 192, 104)
    dome(g, 160, 82, 30)
    for x in (96, 224):
        g.rect(x - 14, 90, x + 14, 104)
        dome(g, x, 90, 13)
    k = p("black")
    arches(k, 90, 130, 112, 134, 3, v=255)
    arches(k, 190, 230, 112, 134, 3, v=255)
    arches(k, 134, 186, 110, 136, 3, v=255)
    arches(k, 134, 186, 88, 100, 5, v=255)
    ground(p("black"), 138, 2)
    p.water(150)
    p.ripples(160, "white", y=153, spread=60)
    t = p("black")
    tree(t, 34, 150, 18)
    tree(t, 288, 150, 20)


@city("BOM", "night")
def _(p):
    p.orb(80, 62, 14)
    g = p("yellow")                                    # the Gateway of India, lit
    g.rect(184, 76, 274, 134)
    g.rect(198, 62, 260, 76)
    dome(g, 229, 62, 15)
    for x in (188, 270):
        g.rect(x - 7, 58, x + 7, 134)
        dome(g, x, 58, 7)
    k = p("black")
    k.arch(212, 88, 246, 140, v=255)
    arches(k, 192, 210, 104, 130, 1, v=255)
    arches(k, 248, 266, 104, 130, 1, v=255)
    skyline(p, "black", "yellow", 0, 150, 90, 124, 134, seed=41)
    p.water(134, "black")
    necklace = p("yellow")
    for i in range(18):
        x = 8 + i * 10
        necklace.disc(x, 148 + 14 * ((x - 100) / 100) ** 2, 1.8)
    p.ripples(229, "yellow", y=139, spread=34)


@city("DEL", "dawn")
def _(p):
    p.orb(86, 80, 30, "yellow")
    g = p("red")                                       # the Qutub tower and India Gate
    g.poly([(52, 146), (62, 24), (76, 24), (86, 146)])
    for y in (50, 80, 112):
        g.rect(54, y, 84, y + 5)
    g.rect(160, 58, 260, 146)
    g.rect(154, 50, 266, 58)
    g.rect(170, 34, 250, 50)
    g.rect(188, 26, 232, 34)
    g.arch(186, 74, 234, 150, v=0)
    k = p("black")
    k.rect(154, 66, 266, 69)
    ground(p("black"), 146, 2)
    tree(p("black"), 120, 148, 13)
    tree(p("black"), 290, 148, 16)


@city("DPS", "sunset")
def _(p):
    p.orb(196, 84, 34)
    volcano(p, 74, 58, 100, "red", snow=False)
    terraces(p, ("green", "black"), 126)
    g = p("black")                                     # a split temple gate
    for side, x in ((-1, 180), (1, 212)):
        for i, (w, top) in enumerate(((44, 118), (34, 96), (25, 76), (16, 56), (8, 38))):
            x0, x1 = (x - w, x) if side < 0 else (x, x + w)
            g.rect(x0, top, x1, 146)
            tip = x0 - 4 if side < 0 else x1 + 4
            g.poly([(x0, top), (tip, top - 7), (x0 + (8 if side < 0 else w - 8), top)])
    palm(g, 290, 152, 80, -10)


@city("TLV", "noon")
def _(p):
    p.orb(232, 88, 26, "red")
    flat_town(p, "white", "blue", 0, 150, 122, (24, 58), seed=17)
    p.water(116)
    p.ripples(232, "yellow", y=121, spread=30)
    ground(p("yellow"), 144, 3)
    b = p("black")
    palm(b, 34, 166, 76, 10)
    umbrella(p, 166, 162, .9, "red", "white")
    umbrella(p, 232, 154, .7, "blue", "white")
    umbrella(p, 286, 164, .85, "green", "white")


@city("KUL", "night")
def _(p):
    skyline(p, "black", "yellow", 0, 318, 112, 134, seed=51)
    g, k = p("white"), p("blue")                       # the Petronas towers and their sky bridge
    for x in (176, 232):
        for w, top in ((36, 62), (28, 44), (20, 30), (12, 20)):
            g.rect(x - w / 2, top, x + w / 2, 146)
        g.line([(x, 4), (x, 22)], 2)
        for y in range(36, 140, 8):
            k.rect(x - 18, y, x + 18, y + 2)
    p("white").rect(192, 76, 216, 82)
    s = p("white")
    s.line([(192, 96), (204, 82), (216, 96)], 2)
    ground(p("black"), 140, 2)
    palms = p("green")
    for x in (34, 74, 282):
        palm(palms, x, 166, 40, 4, .8)


@city("MNL", "sunset")
def _(p):
    p.orb(178, 96, 46, "white")
    wall(p("black"), [(-6, 116), (44, 110), (92, 118)], 34, 5)
    a = p("yellow")
    a.arch(34, 124, 56, 146, v=255)
    p.water(132)
    p.ripples(178, "yellow", y=137, spread=50)
    g = p("black")
    ground(g, 162, 3)
    for x, h, lean in ((262, 100, -14), (296, 74, 8), (232, 62, -6)):
        palm(g, x, 164, h, lean)
    canoe(g, 112, 150, .9)


@city("SIN", "dusk")
def _(p):
    p.orb(70, 80, 16)
    skyline(p, "black", "yellow", 0, 110, 100, 126, seed=61)
    g = p("black")                                     # the Supertrees
    for x, top, r in ((140, 62, 30), (210, 34, 42), (278, 66, 30)):
        g.poly([(x - 8, 146), (x - 3, top + 20), (x + 3, top + 20), (x + 8, 146)])
        for i in range(-5, 6):
            g.line([(x, top + 26), (x + i * r / 5, top + abs(i) * 1.4)], 2)
        g.line([(x - r, top + 7), (x - r * .5, top + 2), (x, top), (x + r * .5, top + 2), (x + r, top + 7)], 2.4)
    y = p("yellow")
    for x, top in ((140, 62), (210, 34), (278, 66)):
        for dx in (-20, -8, 8, 20):
            y.disc(x + dx, top + 8 + abs(dx) * .1, 1.8)
    g = p("black")
    g.line([(140, 76), (210, 62), (278, 80)], 2.4)
    hills(p("green"), 146, 5, 22, 1)


@city("ICN", "coral")
def _(p):
    p.orb(250, 50, 24, "yellow")
    hills(p("blue"), 92, 24, 36, 2)
    hills(p("green"), 118, 8, 50, 4)
    k = p("black")                                     # a palace hall under double eaves
    tier_roof(k, 156, 78, 126, 28)
    tier_roof(k, 156, 108, 168, 20)
    r = p("red")
    r.rect(102, 77, 210, 90)
    r.rect(92, 107, 220, 136)
    k = p("black")
    for x in range(96, 224, 20):
        k.rect(x, 107, x + 5, 136)
    k.rect(78, 136, 234, 142)
    k.rect(64, 142, 248, H)
    blooms(p("white"), 270, 318, 100, 140, 46, 4, seed=4)
    t = p("black")
    t.line([(300, 170), (294, 126)], 5)


@city("TPE", "night")
def _(p):
    p.orb(84, 56, 14)
    hills(p("black"), 112, 10, 30, 2)
    g = p("green")                                     # Taipei 101, stacked like bamboo
    for i in range(8):
        y = 122 - i * 11
        g.poly([(204, y), (199, y - 11), (233, y - 11), (228, y)])
    g.rect(208, 22, 224, 34)
    g.line([(216, 4), (216, 24)], 2.4)
    g.rect(196, 122, 236, 140)
    w = p("yellow")
    for i in range(8):
        w.rect(208, 115 - i * 11, 224, 117 - i * 11)
    skyline(p, "black", "yellow", 0, 318, 120, 134, seed=71)
    lanterns(p, 40, 150, 58, 16, 5, ("red",), "white")


@city("BKK", "sunset")
def _(p):
    p.orb(96, 82, 36)
    g = p("black")
    prang(g, 214, 142, 126, 60)
    for x in (164, 264):
        prang(g, x, 142, 66, 30)
    g.rect(150, 132, 278, 142)
    p.water(140)
    p.ripples(96, "white", y=145, spread=34)
    p.ripples(214, "yellow", y=145, spread=44)
    longtail(p, 90, 152, 1.0)


@city("HKT", "noon")
def _(p):
    p.orb(188, 76, 24, "red")
    g = p("green")
    karst(g, 62, 56, 36)
    karst(g, 114, 98, 22)
    karst(g, 270, 40, 34)
    p.water(130)
    p.ripples(188, "white", y=135, spread=36)
    ground(p("white"), 166, 2)
    longtail(p, 182, 154, 1.5)


@city("AUH", "dusk")
def _(p):
    g = p("white")                                     # the Grand Mosque
    g.rect(64, 104, 256, 136)
    dome(g, 160, 104, 34)
    for x, r in ((106, 20), (214, 20), (78, 11), (242, 11)):
        g.rect(x - r, 96, x + r, 104)
        dome(g, x, 96, r)
    for x, h in ((48, 108), (122, 80), (198, 80), (272, 108)):
        minaret(g, x, 136, h, 8)
    arches(p("blue"), 68, 252, 114, 134, 13, v=255)
    p.water(136)
    p.ripples(160, "white", y=141, spread=80)


@city("DXB", "sunset")
def _(p):
    p.orb(92, 76, 30)
    skyline(p, "red", None, 130, 318, 90, 126, seed=81)
    g = p("black")                                     # Burj Khalifa
    for w, top in ((26, 108), (20, 86), (15, 64), (10, 44), (6, 28)):
        g.rect(214 - w / 2 - 2, top, 214 + w / 2, 160)
    g.line([(213, 4), (213, 30)], 2.4)
    sail = p("black")
    sail.poly([(268, 160), (268, 68), (286, 82), (296, 106), (296, 160)], curve=False)
    dunes(p, "red", "black", 140)
    _camel(p("black"), 62, 150, .7)


@city("DAD", "night")
def _(p):
    hills(p("black"), 104, 16, 34, 1)
    g = p("yellow")                                    # the Dragon Bridge
    pts = [(x, 92 - 30 * math.sin((x - 20) / 30)) for x in range(20, 262, 6)]
    g.line(pts, 6)
    g.poly([(256, 70), (272, 54), (286, 56), (298, 66), (284, 68), (296, 78), (276, 80), (262, 86)])
    for x, y in pts[2::3]:
        g.line([(x, y - 3), (x - 4, y - 11)], 2)
    for x, y in pts[4::8]:
        g.line([(x, y), (x, 122)], 1.6)
    fire = p("red")
    fire.poly([(296, 68), (316, 58), (308, 70), (318, 76), (298, 76)])
    d = p("white")
    d.rect(0, 120, W, 125)
    p.water(134, "black")
    p.ripples(150, "yellow", y=138, spread=110)
    lantern(p, 44, 141, 8, "red", "white")


@city("HAN", "dawn")
def _(p):
    p.orb(238, 54, 24, "red")
    g = p("blue")
    karst(g, 190, 62, 30)
    karst(g, 298, 88, 26)
    g = p("green")
    karst(g, 74, 48, 40)
    karst(g, 132, 92, 24)
    karst(g, 262, 76, 24)
    p.water(130)
    p.ripples(204, "white", y=135, spread=60)
    junk(p, 192, 150, .95)
    canoe(p("black"), 60, 158, .8)


@city("SGN", "coral")
def _(p):
    p.orb(252, 58, 26, "yellow")
    g = p("black")                                     # Ben Thanh Market and its clock
    g.rect(70, 104, 250, 140)
    g.poly([(70, 104), (96, 88), (224, 88), (250, 104)])
    g.rect(142, 56, 178, 104)
    g.poly([(136, 58), (160, 36), (184, 58)])
    p("white").disc(160, 72, 11)
    h = p("black")
    h.line([(160, 72), (160, 64)], 2)
    h.line([(160, 72), (167, 72)], 2)
    a = p("yellow")
    a.arch(148, 112, 172, 140, v=255)
    arches(a, 78, 138, 118, 138, 4, v=255)
    arches(a, 182, 242, 118, 138, 4, v=255)
    ground(p("black"), 140, 2)
    t = p("green")
    palm(t, 36, 150, 70, 8)
    palm(t, 288, 150, 80, -8)
    lanterns(p, 40, 280, 144, 6, 9, ("red", "yellow"), "white")


# ---- Europe ----
@city("VIE", "night")
def _(p):
    p.orb(84, 58, 14)
    g = p("yellow")                                    # St Stephen's cathedral
    g.rect(120, 100, 226, 140)
    g.poly([(120, 100), (146, 68), (200, 68), (226, 100)])
    spire(g, 238, 140, 134, 24)
    for dx in (-13, 13):
        spire(g, 238 + dx, 140, 74, 8)
    k = p("black")
    for i in range(5):
        k.line([(128 + i * 20, 100), (150 + i * 12, 72)], 2)
    arches(k, 126, 220, 110, 136, 5, v=255)
    k.arch(233, 104, 243, 130, v=255)
    old_town(p, ("black",), "black", "yellow", 0, 118, 146, (20, 34), seed=5)
    old_town(p, ("black",), "black", "yellow", 254, 318, 146, (20, 34), seed=6)
    ground(p("black"), 142, 1)


@city("DBV", "day")
def _(p):
    p.orb(70, 76, 19, "yellow")
    old_town(p, ("white", "yellow"), "red", "black", 110, 300, 120, (16, 30), seed=7)
    g = p("white")
    square_tower(g, 196, 120, 60, 18, "tiers")
    w = p("black")
    wall(w, [(76, 116), (128, 112), (178, 120), (240, 112), (318, 118)], 28)
    w.rect(276, 86, 308, 140)
    w.ell(276, 80, 308, 94)
    p("black").poly([(60, 148), (78, 112), (100, 110), (112, 148)])
    p.water(138)
    p.ripples(150, "white", y=143, spread=90)
    sailboat(p, 40, 156, .8)


@city("PRG", "dawn")
def _(p):
    p.orb(248, 62, 26, "red")
    hills(p("blue"), 112, 8, 50, 1)
    g = p("blue")                                       # the castle and St Vitus
    g.rect(52, 86, 196, 112)
    for x, h in ((96, 74), (118, 96), (138, 70), (174, 52)):
        spire(g, x, 112, h, 13)
    k = p("black")
    stone_bridge(k, 122, 5, 0, 318, 150)
    for x, h in ((36, 72), (282, 72)):
        k.rect(x - 14, 122 - h + 20, x + 14, 126)
        k.poly([(x - 17, 122 - h + 20), (x, 122 - h - 12), (x + 17, 122 - h + 20)])
    for x in (92, 160, 224):
        person(k, x, 118, .7)
    p("yellow").arch(30, 98, 42, 118, v=255)
    p("yellow").arch(276, 98, 288, 118, v=255)
    p.water(150)
    p.ripples(248, "red", y=153, spread=34)


@city("CPH", "day")
def _(p):
    p.orb(68, 40, 15, "yellow")
    old_town(p, ("red", "yellow", "blue", "white", "green"), "black", "black", 4, 314, 126, (38, 62), seed=12)
    p.water(130)
    m = p("black")
    for x, h in ((70, 74), (100, 52), (246, 66)):
        m.line([(x, 150), (x, 150 - h)], 2)
        m.line([(x - 12, 160 - h), (x + 12, 160 - h)], 1.6)
    for x in (84, 250):
        canoe(p("black"), x, 148, 1.1, rower=False)
    p.ripples(170, "white", y=144, spread=110)


@city("HEL", "noon")
def _(p):
    g = p("white")                                     # the white cathedral and its green domes
    g.rect(108, 66, 212, 116)
    g.rect(136, 46, 184, 66)
    columns(g, 160, 100, 72, 24, 6)
    g.poly([(96, 116), (224, 116), (252, 134), (68, 134)])
    d = p("green")
    dome(d, 160, 46, 23)
    for x in (116, 204):
        dome(d, x, 66, 11)
    k = p("blue")
    arches(k, 112, 130, 78, 104, 1, v=255)
    arches(k, 190, 208, 78, 104, 1, v=255)
    for y in (120, 126, 131):
        k.rect(72, y, 248, y + 1.5)
    old_town(p, ("yellow", "red"), "black", "black", 0, 70, 134, (20, 32), seed=8)
    old_town(p, ("red", "yellow"), "black", "black", 252, 318, 134, (20, 32), seed=9)
    p.water(134)
    p.ripples(160, "white", y=139, spread=60)
    ferry(p, 262, 154, .8)


@city("NCE", "noon")
def _(p):
    p.orb(238, 58, 24, "red")
    hills(p("green"), 96, 14, 44, 2.6)
    old_town(p, ("red", "yellow", "white"), "red", "black", 0, 120, 114, (18, 32), seed=15)
    p.water(106)
    p.ripples(226, "white", y=110, spread=40)
    b = p("white")
    b.poly([(0, 110), (64, 122), (200, 150), (318, 166), (318, H), (0, H)])
    r = p("black")
    r.line([(0, 122), (120, 140), (318, 170)], 2)
    palm(r, 36, 146, 70, 4)
    palm(r, 104, 154, 54, 2, .8)
    for x, y in ((128, 168), (182, 170)):
        umbrella(p, x, y, .6, "red", "yellow")
    sailboat(p, 270, 134, .7)


@city("BER", "dusk")
def _(p):
    g = p("black")                                     # the Brandenburg Gate and TV tower
    g.line([(272, 146), (272, 24)], 4)
    g.disc(272, 52, 13)
    g.line([(272, 4), (272, 26)], 2)
    columns(g, 148, 146, 150, 56, 6, False)
    g.rect(86, 66, 210, 82)
    g.rect(118, 56, 178, 66)
    for dx in (-18, -6, 6, 18):                         # the chariot
        g.disc(148 + dx, 46, 4)
        g.line([(148 + dx, 46), (148 + dx, 58)], 3)
    g.line([(148, 30), (148, 46)], 2.4)
    g.disc(148, 30, 5)
    y = p("yellow")
    y.rect(94, 72, 202, 74)
    w = p("white")
    w.rect(262, 50, 282, 53)
    ground(p("black"), 146, 1)
    tree(p("black"), 36, 150, 17)


@city("MUC", "noon")
def _(p):
    mountain(p, 70, 72, 100, "blue", depth=17)
    mountain(p, 250, 84, 96, "blue", depth=14)
    g = p("red")                                       # the Frauenkirche
    g.rect(134, 92, 190, 138)
    g.poly([(134, 92), (162, 68), (190, 92)])
    for x in (126, 198):
        g.rect(x - 12, 58, x + 12, 138)
    d = p("green")
    for x in (126, 198):
        onion(d, x, 60, 14)
    k = p("white")
    for x in (126, 198):
        arches(k, x - 7, x + 7, 72, 90, 1, v=255)
    k.disc(162, 96, 8)
    old_town(p, ("white", "yellow"), "red", "black", 0, 110, 146, (16, 28), seed=16)
    old_town(p, ("yellow", "white"), "red", "black", 214, 318, 146, (16, 28), seed=18)
    ground(p("green"), 146, 2)
    for x in (142, 176):                                # beer steins
        s = p("yellow")
        s.rect(x - 8, 146, x + 8, 166)
        s.disc(x + 9, 156, 6)
        s.disc(x + 9, 156, 3, v=0)
        f = p("white")
        for dx in (-6, 0, 6):
            f.disc(x + dx, 146, 4.5)


@city("ATH", "sunset")
def _(p):
    p.orb(78, 82, 30)
    p("red").poly([(60, 146), (104, 98), (128, 90), (246, 88), (270, 104), (318, 132), (318, 146)])
    g = p("black")
    columns(g, 186, 92, 122, 40, 8)
    g.poly([(176, 40), (188, 52), (200, 44)], v=0)
    hills(p("black"), 140, 8, 30, 3)
    flat_town(p, "white", "black", 0, 318, 156, (6, 16), seed=19)
    t = p("black")
    for x, h in ((34, 62), (50, 44), (288, 48)):
        cypress(t, x, 156, h)


@city("JMK", "noon")
def _(p):
    p.orb(84, 74, 19, "red")
    p("green").poly([(100, 140), (170, 100), (240, 92), (318, 106), (318, 140)])
    windmill(p, 196, 102, 40, "white", "black", .2)
    windmill(p, 256, 96, 46, "white", "black", .7)
    flat_town(p, "white", "blue", 0, 180, 140, (16, 38), seed=23, domes="blue")
    p.water(138)
    p.ripples(200, "white", y=143, spread=80)
    canoe(p("red"), 256, 154, 1.0, rower=False)


@city("JTR", "sunset")
def _(p):
    p.orb(76, 92, 34)
    p.water(116)
    p.ripples(76, "yellow", y=121, spread=34)
    p("black").poly([(96, H), (122, 150), (138, 124), (170, 116), (196, 92), (234, 96), (262, 78), (318, 80), (318, H)])
    w = p("white")
    for x, y, bw, bh in ((140, 108, 30, 20), (168, 98, 26, 28), (196, 80, 36, 26), (236, 66, 30, 30), (266, 68, 44, 24),
                         (206, 108, 40, 18), (252, 98, 34, 22), (160, 130, 36, 16), (230, 128, 52, 20)):
        w.rect(x, y, x + bw, y + bh)
    d = p("blue")
    for x, y, r in ((214, 80, 16), (288, 68, 13), (182, 98, 10)):
        dome(d, x, y, r)
    k = p("blue")
    for x, y in ((146, 114), (174, 108), (204, 90), (244, 80), (276, 78), (216, 114), (262, 106), (170, 136),
                 (242, 134), (264, 134)):
        k.arch(x, y, x + 6, y + 10, v=255)
    blooms(p("red"), 282, 316, 100, 128, 18, 3, seed=6)


@city("BUD", "night")
def _(p):
    p.orb(72, 58, 13)
    g = p("yellow")                                    # Parliament, lit, with the Chain Bridge in front
    g.rect(150, 94, 310, 128)
    dome(g, 230, 80, 18)
    g.rect(212, 80, 248, 94)
    for x, h in ((158, 46), (188, 56), (206, 50), (254, 50), (272, 56), (302, 46)):
        spire(g, x, 128, h, 8)
    arches(p("black"), 154, 306, 104, 124, 17, v=255)
    suspension(p, "white", (56, 176), 122, 78, stone=True)
    p.water(134, "black")
    p.ripples(230, "yellow", y=139, spread=60)
    p.ripples(70, "white", y=139, spread=40)


@city("DUB", "dawn")
def _(p):
    p.orb(248, 60, 24, "red")
    hills(p("green"), 106, 14, 50, 4)
    old_town(p, ("red", "red", "red"), "black", "white", 4, 314, 134, (36, 52), seed=26)
    d = p("black")
    for i, x in enumerate(range(12, 300, 25)):
        d.arch(x, 116, x + 10, 134, v=255)
    for i, x in enumerate(range(12, 300, 50)):
        p(("yellow", "blue", "green")[i % 3]).arch(x + 1, 118, x + 9, 134, v=255)
    ground(p("black"), 136, 1)
    p.water(150)
    arch_bridge(p("white"), 70, 250, 146, 16, 8)
    p.ripples(160, "white", y=162, spread=90)


@city("MXP", "coral")
def _(p):
    p.orb(70, 84, 26, "yellow")
    g = p("black")                                     # the Duomo's forest of spires
    g.rect(86, 100, 258, 144)
    g.poly([(86, 102), (172, 52), (258, 102)])
    for x, h in ((90, 66), (112, 62), (134, 78), (154, 88), (172, 124), (190, 88), (210, 78), (232, 62), (254, 66)):
        g.rect(x - 4, 144 - h * .8, x + 4, 110)
        g.poly([(x - 4, 144 - h * .8), (x, 144 - h - 14), (x + 4, 144 - h * .8)])
        g.disc(x, 144 - h - 14, 2)
    a = p("yellow")
    arches(a, 96, 248, 114, 140, 7, v=255)
    a.disc(172, 90, 7)
    ground(p("black"), 144, 1)
    old_town(p, ("red",), "black", "white", 270, 318, 146, (26, 38), seed=29)


@city("MLA", "noon")
def _(p):
    p.orb(64, 78, 19, "red")
    g = p("red")                                       # honey-stone Valletta
    g.rect(108, 92, 304, 134)
    dome(g, 190, 78, 25)
    g.rect(168, 78, 212, 92)
    spire(g, 248, 100, 68, 14)
    for x in (120, 140, 276):
        square_tower(g, x, 100, 30, 14, "pyramid")
    k = p("yellow")
    for y in (100, 116):
        arches(k, 114, 298, y, y + 11, 15, v=255)
    wall(p("black"), [(96, 122), (170, 126), (240, 120), (318, 124)], 20)
    p.water(134)
    p.ripples(190, "white", y=139, spread=80)
    b = p("yellow")                                     # a painted luzzu boat
    canoe(b, 64, 154, 1.2, rower=False)
    p("red").rect(36, 155, 92, 158)
    p("black").disc(40, 148, 2.4)


@city("AMS", "dawn")
def _(p):
    p.orb(70, 76, 18, "red")
    old_town(p, ("red", "black", "red", "blue"), "black", "white", 92, 318, 122, (46, 72), seed=33, step=True)
    old_town(p, ("black", "red"), "black", "white", 0, 92, 122, (20, 34), seed=34, step=True)
    p.water(124)
    b = p("black")
    stone_bridge(b, 138, 3, 0, 318, 156)
    b.line([(0, 124), (318, 124)], 2)
    for x in range(8, 318, 20):
        b.line([(x, 124), (x, 136)], 1.4)
    bicycle(p("white"), 96, 134, .9)
    bicycle(p("white"), 232, 134, .9)
    p.water(156)
    p.ripples(160, "white", y=159, spread=130)


@city("OSL", "day")
def _(p):
    p("blue").poly([(0, 118), (0, 90), (52, 66), (96, 94), (128, 80), (170, 112)])
    mountain(p, 250, 56, 100, "black", depth=18)
    forest(p("green"), 0, 140, 126, 30, seed=3)
    forest(p("green"), 200, 318, 130, 26, seed=4)
    p.water(128)
    g = p("white")                                     # the sloping marble opera house
    g.poly([(70, 136), (150, 106), (186, 106), (186, 118), (232, 136)])
    g.rect(150, 88, 178, 106)
    k = p("blue")
    for x in (154, 162, 170):
        k.rect(x, 92, x + 4, 104)
    p.ripples(150, "white", y=141, spread=70)
    ferry(p, 262, 154, .9)


@city("TOS", "night")
def _(p):
    for base, height, phase in ((24, 26, 1.0), (58, 14, 3.0)):
        upper = [(x, base + 12 * math.sin(x / 40 + phase) + 5 * math.sin(x / 14)) for x in range(0, W + 6, 6)]
        p("green").poly(upper + [(x, y + height * (.6 + .4 * math.sin(x / 23 + phase))) for x, y in reversed(upper)])
    mountain(p, 60, 72, 92, "black", depth=26)
    mountain(p, 252, 62, 110, "black", depth=30)
    ground(p("white"), 134, 3)
    s = p("black")                                     # a dog sled
    for x in (96, 128, 160):
        s.poly([(x - 13, 143), (x + 6, 141), (x + 9, 132), (x + 12, 137), (x + 18, 139), (x + 11, 144), (x + 10, 147),
                (x - 10, 148)])
        for dx, ex in ((-10, -15), (-6, -3), (7, 5), (10, 15)):
            s.line([(x + dx, 145), (x + ex, 158)], 2.4)
        s.line([(x - 12, 143), (x - 18, 136)], 2.4)
    s.line([(178, 140), (222, 144)], 1.2)
    s.line([(218, 160), (262, 160), (268, 154)], 2.4)
    s.line([(224, 160), (228, 146), (252, 146), (250, 160)], 2.4)
    person(s, 260, 160, 1.15)
    forest(p("black"), 0, 60, 164, 36, seed=8)
    forest(p("black"), 286, 318, 158, 32, seed=9)


@city("KRK", "sunset")
def _(p):
    p.orb(70, 80, 24)
    g = p("black")                                     # St Mary's two towers over the Cloth Hall
    square_tower(g, 196, 140, 86, 28, "pyramid")
    g.line([(196, 22), (196, 34)], 2)
    square_tower(g, 240, 140, 68, 26, "none")
    onion(g, 240, 72, 13)
    a = p("yellow")
    for x, t in ((196, 66), (240, 82)):
        a.arch(x - 4, t, x + 4, t + 20, v=255)
    k = p("black")
    k.rect(36, 106, 180, 140)
    for x in range(36, 180, 16):
        k.poly([(x, 106), (x + 8, 92), (x + 16, 106)])
    arches(p("yellow"), 42, 176, 118, 140, 8, v=255)
    ground(p("black"), 140, 2)
    old_town(p, ("red",), "black", "yellow", 260, 318, 142, (20, 32), seed=36)


@city("LIS", "noon")
def _(p):
    p.orb(248, 56, 22, "red")
    old_town(p, ("white", "red", "white"), "red", "black", 0, 318, 112, (18, 40), seed=38)
    hill = p("black")
    hill.poly([(0, 138), (318, 110), (318, H), (0, H)])
    t = p("red")                                       # the yellow tram, in red against the pale sky
    t.poly([(96, 92), (206, 82), (208, 122), (98, 132)])
    b = p("yellow")
    b.poly([(99, 96), (203, 87), (204, 108), (100, 117)])
    g = p("black")
    for i in range(5):
        x = 105 + i * 20
        g.poly([(x, 98 - i * 1.8), (x + 13, 97 - i * 1.8), (x + 13, 112 - i * 1.8), (x, 113 - i * 1.8)])
    g.line([(150, 86), (172, 58)], 2)
    g.line([(0, 62), (318, 52)], 1.2)
    g.disc(120, 133, 7)
    g.disc(186, 127, 7)
    r = p("white")
    r.line([(0, 150), (318, 122)], 1.6)


@city("OPO", "sunset")
def _(p):
    p.orb(196, 74, 30)
    old_town(p, ("black", "black"), "black", "yellow", 0, 96, 130, (30, 62), seed=39)
    old_town(p, ("black", "black"), "black", "yellow", 240, 318, 130, (26, 52), seed=40)
    arch_bridge(p("black"), 66, 272, 82, 54, 12)
    p.water(134)
    p.ripples(196, "yellow", y=139, spread=40)
    b = p("black")                                     # a port-wine boat with barrels
    canoe(b, 112, 154, 1.5, rower=False)
    for x in (94, 112, 130):
        b.ell(x - 8, 138, x + 8, 151)
    b.line([(154, 150), (162, 122)], 2.4)
    p("white").poly([(160, 124), (160, 142), (146, 142)])


@city("BCN", "coral")
def _(p):
    p.orb(64, 82, 26, "yellow")
    g = p("black")                                     # the Sagrada Familia
    for x, h, w in ((132, 78, 14), (152, 108, 16), (176, 128, 18), (200, 108, 16), (220, 78, 14)):
        g.poly([(x - w / 2, 142), (x - w * .42, 142 - h * .7), (x, 142 - h), (x + w * .42, 142 - h * .7),
                (x + w / 2, 142)])
        g.line([(x - 5, 142 - h - 2), (x + 5, 142 - h - 2)], 2)
        g.line([(x, 142 - h - 8), (x, 142 - h + 2)], 2)
    g.rect(128, 112, 224, 142)
    g.poly([(150, 114), (176, 84), (202, 114)])
    a = p("yellow")
    arches(a, 134, 218, 120, 142, 3, v=255)
    for x, h in ((152, 108), (176, 128), (200, 108)):
        for i in range(3):
            a.rect(x - 2, 142 - h * .8 + i * 11, x + 2, 142 - h * .8 + 6 + i * 11)
    old_town(p, ("red",), "red", "black", 0, 126, 142, (14, 26), seed=42)
    old_town(p, ("red",), "red", "black", 228, 318, 142, (14, 26), seed=43)
    ground(p("yellow"), 148, 2)
    p.water(158)
    palm(p("black"), 284, 160, 64, -8)


@city("MAD", "dusk")
def _(p):
    p.orb(70, 82, 15)
    g = p("white")                                     # the Metropolis dome and the Puerta de Alcala
    g.rect(206, 70, 268, 140)
    dome(g, 237, 70, 27)
    a = p("blue")
    for y in (80, 102):
        arches(a, 210, 264, y, y + 15, 4, v=255)
    k = p("black")
    k.line([(237, 20), (237, 36)], 2)
    k.disc(237, 20, 3.5)
    g = p("black")
    g.rect(62, 96, 188, 140)
    g.rect(92, 80, 158, 96)
    g.poly([(96, 80), (125, 66), (154, 80)])
    for x in (80, 125, 170):
        g.arch(x - 12, 106 if x == 125 else 112, x + 12, 150, v=0)
    ground(p("green"), 140, 2)
    t = p("black")
    tree(t, 30, 152, 19)
    tree(t, 296, 152, 17)


@city("SVQ", "sunset")
def _(p):
    p.orb(160, 62, 26)
    g = p("black")                                      # the Plaza de Espana: two towers and a long arcade
    for x in (50, 268):
        square_tower(g, x, 122, 74, 18, "tiers")
    g.poly([(16, 128), (16, 98), (90, 90), (130, 86), (190, 86), (228, 90), (302, 98), (302, 128)])
    g.rect(138, 74, 182, 90)
    g.poly([(134, 76), (160, 62), (186, 76)])
    a = p("yellow")
    arches(a, 22, 132, 104, 122, 8, v=255)
    arches(a, 186, 296, 104, 122, 8, v=255)
    a.arch(150, 96, 170, 124, v=255)
    for x in (50, 268):
        a.arch(x - 4, 60, x + 4, 76, v=255)
    ground(p("black"), 126, 1)
    p.water(132)
    p.ripples(160, "yellow", y=137, spread=36)
    b = p("white")                                      # a tiled footbridge over the canal
    pts = [(x, 152 - 14 * math.sin(math.pi * (x - 70) / 180)) for x in range(70, 251, 6)]
    b.line(pts, 5)
    b.line([(x, y - 9) for x, y in pts], 1.8)
    for x, y in pts[1::3]:
        b.line([(x, y), (x, y - 9)], 1.8)
    for x in (30, 290):
        t = p("black")
        t.rect(x - 2, 130, x + 2, 168)
        p("green").disc(x, 128, 21)
        blooms(p("red"), x - 14, x + 14, 114, 142, 9, 3, seed=x)


@city("ARN", "day")
def _(p):
    p.orb(66, 76, 18, "yellow")
    old_town(p, ("red", "yellow", "red", "white"), "black", "black", 70, 300, 120, (26, 48), seed=44, step=True)
    g = p("black")
    spire(g, 190, 100, 88, 14)
    ground(p("black"), 122, 1)
    p.water(126)
    r = p("black")
    for x, y, rx in ((20, 134, 30), (300, 130, 36)):
        r.ell(x - rx, y - 8, x + rx, y + 10)
    forest(p("green"), 0, 40, 132, 30, seed=11)
    forest(p("green"), 282, 318, 126, 28, seed=12)
    sailboat(p, 108, 152, 1.0, "white", "red")
    ferry(p, 232, 150, .9)
    p.ripples(170, "white", y=156, spread=100)


@city("ZRH", "noon")
def _(p):
    mountain(p, 92, 68, 104, "blue", depth=24)
    mountain(p, 228, 78, 90, "blue", depth=20)
    old_town(p, ("white", "red"), "black", "black", 24, 296, 126, (14, 26), seed=45)
    g = p("black")
    for x in (104, 128):
        square_tower(g, x, 120, 40, 16, "none")
        dome(g, x, 80, 9)
    spire(g, 224, 120, 74, 14)
    p("yellow").disc(224, 92, 5)
    p.water(126)
    p.ripples(160, "white", y=131, spread=120)
    sailboat(p, 214, 154, .9, "red")
    s = p("white")                                      # a swan
    s.poly([(74, 150), (92, 144), (108, 148), (116, 140), (118, 154), (104, 162), (82, 162)], curve=True)
    s.line([(80, 152), (72, 142), (78, 130), (86, 132)], 4)
    p("red").poly([(85, 130), (94, 134), (84, 136)])


@city("EDI", "dusk")
def _(p):
    p.orb(264, 46, 16)
    p("black").poly([(196, 140), (232, 92), (256, 96), (276, 76), (318, 100), (318, 140)])
    p("black").poly([(30, 146), (56, 108), (68, 86), (96, 76), (150, 80), (178, 108), (210, 146)])
    g = p("black")
    castle(g, 116, 82, 96, 24, False)
    g.rect(78, 40, 100, 66)
    g.poly([(76, 40), (89, 26), (102, 40)])
    square_tower(g, 148, 70, 24, 24, "crenel")
    y = p("yellow")
    for x in (84, 106, 122, 142, 154):
        y.rect(x, 64, x + 4, 72)
    old_town(p, ("black",), "black", "yellow", 0, 318, 156, (14, 34), seed=46, step=True)


@city("GLA", "night")
def _(p):
    p.orb(82, 60, 13)
    g = p("red")                                       # the university tower above the Clyde
    g.rect(56, 92, 150, 134)
    spire(g, 104, 134, 122, 22)
    for x in (62, 144):
        spire(g, x, 134, 60, 12)
    a = p("yellow")
    arches(a, 60, 92, 104, 122, 3, v=255)
    arches(a, 116, 148, 104, 122, 3, v=255)
    a.arch(99, 74, 109, 94, v=255)
    old_town(p, ("black",), "black", "yellow", 156, 318, 134, (20, 40), seed=47)
    w = p("white")                                      # the Armadillo
    for i, (x, r) in enumerate(((182, 16), (204, 22), (232, 30))):
        w.poly(_curve_shell(x, r, 134))
    p.water(134, "black")
    p.ripples(104, "red", y=139, spread=30)
    p.ripples(220, "white", y=139, spread=50)


def _curve_shell(x, r, base):
    return [(x + r * math.cos(t), base - r * .95 * math.sin(t)) for t in (math.pi - i * math.pi / 16 for i in range(17))]


@city("LHR", "coral")
def _(p):
    p.orb(92, 76, 30, "yellow")
    g = p("blue")                                       # the London Eye
    cx, cy, r = 80, 82, 52
    ring = [(cx + r * math.cos(a / 20 * math.pi), cy + r * math.sin(a / 20 * math.pi)) for a in range(41)]
    g.line(ring, 2.6)
    for x, y in ring[::4]:
        g.line([(cx, cy), (x, y)], 1.2)
        g.disc(x, y, 4)
    g.line([(cx - 24, 140), (cx, cy), (cx + 24, 140)], 4)
    k = p("black")
    k.rect(176, 100, 318, 140)
    for x in range(180, 318, 14):
        spire(k, x, 104, 24, 6)
    arches(p("yellow"), 180, 314, 110, 136, 11, v=255)
    clock_tower(p, 192, 140, 126, "black", "yellow", 24)
    p.water(136)
    p.ripples(120, "white", y=141, spread=90)
    f = p("red")                                        # a double-decker bus
    f.rect(244, 124, 290, 156)
    w = p("white")
    for i in range(4):
        w.rect(248 + i * 11, 129, 255 + i * 11, 137)
        w.rect(248 + i * 11, 142, 255 + i * 11, 149)
    k = p("black")
    k.disc(254, 157, 5)
    k.disc(280, 157, 5)
    k.rect(236, 160, 300, 164)


@city("MAN", "noon")
def _(p):
    p.orb(246, 54, 22, "red")
    hills(p("green"), 94, 12, 50, 1.5)
    old_town(p, ("red", "red"), "black", "yellow", 0, 150, 134, (26, 44), seed=48)
    k = p("black")
    k.rect(116, 46, 128, 110)
    k.rect(113, 42, 131, 48)
    s = p("white")
    for x, y, r in ((134, 36, 7), (146, 30, 9), (161, 28, 7)):
        s.disc(x, y, r)
    g = p("black")                                      # the stadium and its floodlights
    g.poly([(160, 134), (170, 106), (300, 106), (310, 134)])
    for x in (168, 302):
        g.line([(x, 134), (x + (8 if x < 200 else -8), 62)], 3)
        g.rect(x - 4 + (8 if x < 200 else -8), 56, x + 8 + (8 if x < 200 else -8), 66)
    a = p("red")
    a.line([(172, 110), (298, 110)], 5)
    ground(p("green"), 134, 1)
    w = p("white")
    w.line([(0, 150), (318, 150)], 1.6)
    w.line([(160, 136), (160, 170)], 1.6)
    b = p("white")
    b.disc(160, 154, 9)
    p("black").disc(160, 154, 3.4)


# ---- the Americas ----
@city("YQB", "night")
def _(p):
    p.orb(70, 56, 14)
    g = p("red")                                       # Chateau Frontenac in the snow
    g.rect(84, 92, 250, 136)
    g.rect(136, 62, 184, 92)
    for x, w, top in ((160, 48, 62), (98, 28, 92), (236, 28, 92), (206, 22, 80)):
        g.rect(x - w / 2, top, x + w / 2, 136)
    r = p("green")
    for x, w, top, h in ((160, 48, 62, 34), (98, 28, 92, 28), (236, 28, 92, 28), (206, 22, 80, 24)):
        r.poly([(x - w / 2 - 2, top), (x, top - h), (x + w / 2 + 2, top)])
        r.line([(x, top - h - 6), (x, top - h + 3)], 2)
    y = p("yellow")
    for yy in (100, 114):
        for x in range(90, 246, 12):
            y.rect(x, yy, x + 5, yy + 7)
    p("black").poly([(40, 146), (76, 130), (260, 130), (296, 146)])
    ground(p("white"), 144, 3)
    forest(p("green"), 0, 60, 158, 40, seed=13)
    forest(p("green"), 272, 318, 158, 38, seed=14)
    blooms(p("white"), 50, 310, 6, 70, 44, 1.2, seed=15)


@city("MZT", "sunset")
def _(p):
    p.orb(96, 96, 40)
    p.water(124)
    p.ripples(96, "yellow", y=129, spread=44)
    g = p("black")
    g.poly([(204, 140), (226, 108), (244, 92), (262, 96), (280, 114), (318, 124), (318, 140)])
    lighthouse(p, 252, 94, 46)
    ground(p("black"), 152, 2)
    w = p("black")
    w.rect(0, 144, 318, 148)
    for x in range(10, 318, 22):
        w.rect(x, 144, x + 4, 156)
    palm(w, 34, 160, 84, 12)
    palm(w, 300, 162, 70, -10)


@city("MTY", "dawn")
def _(p):
    p.orb(240, 46, 20, "red")
    p("blue").poly([(0, 118), (34, 90), (62, 100), (92, 46), (108, 66), (122, 56), (136, 86), (150, 72), (170, 40),
                    (182, 62), (196, 58), (230, 100), (270, 86), (318, 112), (318, 134), (0, 134)])
    skyline(p, "black", "yellow", 90, 250, 104, 126, seed=53)
    ground(p("yellow"), 138, 2)
    p.water(150)
    p.ripples(160, "white", y=153, spread=130)
    g = p("green")
    saguaro(g, 40, 150, 62)
    saguaro(g, 288, 148, 50)


@city("SJD", "noon")
def _(p):
    p.orb(196, 80, 30, "red")
    g = p("black")                                     # the Arch of Cabo San Lucas
    g.poly([(52, 134), (58, 94), (74, 70), (88, 76), (104, 54), (128, 62), (146, 78), (150, 102), (162, 110),
            (170, 134), (134, 134), (130, 104), (116, 94), (102, 100), (96, 134)])
    karst(g, 30, 96, 18, 134)
    karst(g, 190, 108, 14, 134)
    p.water(132)
    p.ripples(196, "white", y=137, spread=44)
    s = p("white")                                      # a whale's tail
    s.poly([(236, 156), (240, 140), (222, 126), (236, 128), (248, 134), (260, 128), (276, 126), (256, 140), (254, 156)],
           curve=False)
    p.ripples(248, "white", y=156, spread=30)


@city("AUS", "dusk")
def _(p):
    skyline(p, "black", "yellow", 0, 200, 66, 112, seed=55)
    g = p("black")                                     # the Capitol, bats and a guitar
    g.rect(204, 92, 300, 128)
    g.rect(232, 68, 272, 92)
    dome(g, 252, 68, 20)
    arches(p("red"), 208, 296, 100, 120, 9, v=255)
    stone_bridge(p("black"), 122, 6, 0, 318, 142)
    p.water(142)
    p.ripples(160, "red", y=147, spread=130)
    b = p("black")
    for x, y, k in ((70, 34, 1.2), (102, 48, .9), (126, 28, .8), (154, 46, 1.0), (178, 30, .7)):
        b.poly([(x - 10 * k, y - 4 * k), (x - 3 * k, y - 2 * k), (x, y - 4 * k), (x + 3 * k, y - 2 * k),
                (x + 10 * k, y - 4 * k), (x + 6 * k, y + 3 * k), (x + 2 * k, y + 1 * k), (x, y + 4 * k),
                (x - 2 * k, y + 1 * k), (x - 6 * k, y + 3 * k)])


@city("BIS", "sunset")
def _(p):
    p.orb(196, 100, 44)
    square_tower(p("black"), 66, 128, 74, 30, "none")
    a = p("yellow")
    for x in range(56, 78, 7):
        a.rect(x, 62, x + 2.5, 118)
    hills(p("red"), 118, 8, 40, 2)
    hills(p("black"), 138, 6, 56, 4)
    w = p("blue")
    w.poly([(150, 134), (176, 134), (160, 146), (212, 158), (240, H), (150, H), (168, 158), (130, 148)])
    bison(p("black"), 258, 142, 1.0)
    g = p("black")
    for x in range(6, 120, 7):
        g.line([(x, 160), (x + 2, 140 + (x * 7) % 9)], 1.4)
        g.ell(x, 136 + (x * 7) % 9, x + 4, 144 + (x * 7) % 9)


@city("BZN", "day")
def _(p):
    mountain(p, 84, 52, 110, "black", depth=30)
    mountain(p, 216, 74, 90, "blue", depth=22)
    ground(p("white"), 134, 3)
    s = p("white")                                      # a geyser and a skier
    s.poly([(238, 136), (244, 92), (238, 66), (248, 54), (254, 40), (264, 56), (274, 62), (262, 74), (260, 100),
            (266, 136)], curve=True)
    for x, y, r in ((250, 44, 10), (236, 62, 7), (274, 58, 9)):
        s.disc(x, y, r)
    ground(p("white"), 140, 4, 7)
    forest(p("green"), 4, 100, 148, 42, seed=16)
    forest(p("green"), 270, 318, 148, 38, seed=17)
    k = p("red")
    person(k, 160, 148, 1.2)
    k = p("black")
    k.line([(140, 152), (184, 148)], 2.4)
    k.line([(166, 128), (182, 146)], 1.6)


@city("DEN", "dawn")
def _(p):
    p.orb(262, 40, 17, "red")
    mountain(p, 64, 66, 92, "blue", depth=24)
    mountain(p, 164, 52, 100, "blue", depth=28)
    mountain(p, 262, 72, 88, "blue", depth=22)
    forest(p("green"), 0, 318, 122, 18, 9, seed=18)
    g = p("red")                                       # Red Rocks
    karst(g, 36, 92, 30, 156)
    karst(g, 282, 82, 30, 156)
    karst(g, 310, 112, 24, 156)
    skyline(p, "black", "yellow", 96, 222, 96, 124, seed=57)
    ground(p("black"), 144, 2)


@city("ELP", "sunset")
def _(p):
    p.orb(232, 76, 32)
    p("red").poly([(0, 128), (30, 92), (50, 98), (82, 56), (100, 72), (118, 66), (146, 98), (176, 92), (214, 128)])
    g = p("black")                                     # the lit star on the mountain
    star = [(100 + (13 if i % 2 == 0 else 5.5) * math.sin(i * math.pi / 5),
             96 - (13 if i % 2 == 0 else 5.5) * math.cos(i * math.pi / 5)) for i in range(10)]
    p("white").poly(star)
    dunes(p, "white", "black", 136)
    c = p("black")
    saguaro(c, 262, 156, 74)
    saguaro(c, 298, 154, 46)
    joshua(c, 46, 156, 48)


@city("JAC", "coral")
def _(p):
    p("blue").poly([(10, 130), (66, 92), (86, 98), (124, 42), (142, 74), (158, 26), (184, 72), (200, 62), (236, 108),
                    (300, 130)])
    s = p("white")
    s.poly([(158, 26), (168, 46), (162, 42), (158, 56), (152, 44), (146, 50)])
    s.poly([(124, 42), (134, 60), (127, 56), (122, 66), (116, 58), (110, 62)])
    s.poly([(200, 62), (214, 78), (204, 76), (198, 84), (192, 72)])
    forest(p("green"), 0, 318, 134, 26, 11, seed=19)
    ground(p("yellow"), 136, 2)
    p.water(150)
    p.ripples(150, "white", y=153, spread=110)
    elk(p("black"), 250, 150, 1.0)


@city("LAS", "night")
def _(p):
    mesa(p("red"), 20, 66, 96, 134, seed=22)
    g = p("yellow")                                    # the Stratosphere tower and the Strip
    g.line([(262, 134), (268, 30)], 4)
    g.line([(282, 134), (276, 30)], 4)
    g.disc(272, 34, 11)
    g.line([(272, 4), (272, 26)], 2)
    skyline(p, "black", "yellow", 0, 318, 100, 126, seed=59)
    w = p("white")                                      # the welcome sign, without its words
    w.poly([(130, 46), (178, 58), (178, 86), (130, 98), (82, 86), (82, 58)])
    r = p("red")
    r.poly([(130, 56), (168, 64), (168, 80), (130, 88), (92, 80), (92, 64)])
    for i in range(7):
        p("yellow").disc(100 + i * 10, 72, 3.6)
    k = p("white")
    for x in (108, 152):
        k.line([(x, 90), (x, 142)], 3.4)
    star = [(130 + (15 if i % 2 == 0 else 5) * math.sin(i * math.pi / 4),
             34 - (15 if i % 2 == 0 else 5) * math.cos(i * math.pi / 4)) for i in range(8)]
    p("red").poly(star)
    ground(p("black"), 142, 2)


@city("LAX", "sunset")
def _(p):
    p.orb(226, 100, 42)
    hills(p("red"), 112, 12, 48, 3.6)
    sign = p("white")                                   # blocks standing in for the hillside sign
    for i in range(9):
        sign.rect(56 + i * 9, 96 - (i % 3), 62 + i * 9, 108 - (i % 3))
    p.water(132)
    p.ripples(226, "yellow", y=137, spread=44)
    ground(p("black"), 158, 3)
    t = p("black")
    for x, h, lean in ((34, 122, 8), (64, 92, -4), (266, 132, -8), (298, 100, 6)):
        t.line([(x, 162), (x + lean * .4, 162 - h * .5), (x + lean, 162 - h)], 3)
        for dx, dy in ((-16, 6), (-13, -7), (0, -11), (13, -7), (16, 6), (7, 10), (-7, 10)):
            t.line([(x + lean, 162 - h), (x + lean + dx * .6, 162 - h + dy - 3), (x + lean + dx, 162 - h + dy + 3)], 2.6)


@city("MSP", "dawn")
def _(p):
    p.orb(268, 46, 19, "red")
    skyline(p, "blue", "white", 70, 250, 38, 88, 104, seed=63)
    p("green").poly([(0, 118), (0, 90), (30, 84), (86, 100), (232, 102), (290, 86), (318, 92), (318, 118)])
    b = p("black")                                      # the Stone Arch Bridge over the river
    stone_bridge(b, 106, 7, 0, 318, 130)
    p.water(130)
    forest(p("black"), 0, 46, 160, 46, seed=93)
    forest(p("black"), 278, 318, 160, 42, seed=94)
    canoe(p("red"), 164, 154, 1.35)
    p.ripples(164, "white", y=163, spread=60)


@city("PSP", "coral")
def _(p):
    p.orb(248, 56, 24, "yellow")
    mountain(p, 90, 70, 130, "blue", depth=14)
    ground(p("yellow"), 130, 2)
    g = p("white")                                     # a mid-century house and its pool
    g.rect(122, 108, 236, 140)
    r = p("black")
    r.poly([(108, 108), (162, 90), (180, 100), (252, 88), (252, 94), (180, 107), (162, 98), (112, 112)])
    k = p("blue")
    for x in (130, 150, 170):
        k.rect(x, 112, x + 16, 138)
    p("red").rect(204, 116, 218, 140)
    p("blue").poly([(96, 150), (250, 150), (270, 166), (80, 166)])
    p.ripples(170, "white", y=153, spread=70)
    t = p("black")
    palm(t, 278, 146, 92, -4)
    palm(t, 300, 146, 66, 6)
    joshua(p("green"), 48, 152, 66)


@city("PHX", "sunset")
def _(p):
    p.orb(92, 72, 28)
    p("red").poly([(96, 134), (132, 112), (158, 84), (178, 78), (192, 88), (204, 70), (224, 76), (252, 108),
                   (268, 104), (318, 134)])
    ground(p("black"), 140, 3)
    c = p("black")
    saguaro(c, 46, 146, 82)
    saguaro(c, 268, 150, 98)
    saguaro(c, 300, 146, 52)
    saguaro(c, 140, 146, 30)


@city("PDX", "dawn")
def _(p):
    p.orb(68, 70, 18, "red")
    volcano(p, 204, 46, 112, "blue", base=124, snow=True)
    forest(p("green"), 0, 318, 126, 28, 10, seed=20)
    arch_bridge(p("black"), 40, 280, 110, 28, 12)
    for x in (92, 228):
        g = p("black")
        square_tower(g, x, 140, 66, 12, "pyramid")
    p.water(134)
    p.ripples(160, "white", y=139, spread=120)


@city("RAP", "day")
def _(p):
    g = p("black")                                     # the carved mountain
    g.poly([(30, 148), (58, 92), (76, 58), (104, 48), (136, 54), (168, 42), (206, 50), (238, 46), (262, 70), (282, 112),
            (306, 148)])
    w = p("white")                                      # four profiles in the granite, not likenesses
    for x, y, k in ((98, 74, 1.0), (144, 80, .95), (190, 72, 1.0), (236, 82, .9)):
        w.poly([(x - 14 * k, y - 14 * k), (x + 2 * k, y - 20 * k), (x + 12 * k, y - 10 * k), (x + 11 * k, y - 2 * k),
                (x + 17 * k, y + 8 * k), (x + 10 * k, y + 9 * k), (x + 11 * k, y + 16 * k), (x + 2 * k, y + 23 * k),
                (x - 12 * k, y + 20 * k)])
    s = p("black")
    for x, y in ((98, 74), (144, 80), (190, 72), (236, 82)):
        s.line([(x - 1, y - 4), (x + 8, y - 4)], 2.4)
        s.line([(x + 2, y + 13), (x + 9, y + 12)], 1.8)
    forest(p("green"), 0, 318, 148, 28, 11, seed=21)
    ground(p("yellow"), 150, 2)
    bison(p("black"), 160, 164, .7)


@city("SLC", "noon")
def _(p):
    mountain(p, 60, 66, 100, "blue", depth=30)
    mountain(p, 232, 56, 118, "blue", depth=34)
    g = p("white")                                     # the six-spired temple
    g.rect(116, 100, 204, 138)
    for x, h, w in ((122, 70, 14), (140, 82, 14), (158, 64, 12), (172, 92, 14), (190, 80, 14), (200, 66, 10)):
        spire(g, x, 138, h, w)
    k = p("blue")
    arches(k, 122, 198, 110, 136, 5, v=255)
    ground(p("green"), 136, 2)
    p.water(148, "white")
    t = p("black")
    for x, y in ((40, 150), (66, 150), (262, 150), (290, 150)):
        cypress(t, x, y, 34)
    p.ripples(160, "blue", y=153, spread=130)


@city("SAT", "sunset")
def _(p):
    p.orb(72, 76, 22)
    g = p("black")                                     # the Alamo
    g.rect(150, 84, 262, 126)
    g.poly([(176, 84), (182, 72), (192, 72), (206, 58), (220, 72), (230, 72), (236, 84)])
    for x in (152, 260):
        g.rect(x - 7, 76, x + 7, 126)
    a = p("yellow")
    a.arch(195, 100, 217, 128, v=255)
    for x in (164, 236):
        a.arch(x, 96, x + 12, 112, v=255)
    a.arch(202, 72, 210, 86, v=255)
    stone_bridge(p("red"), 122, 2, 0, 130, 144)
    ground(p("black"), 126, 1)
    p.water(134)
    p.ripples(206, "yellow", y=138, spread=50)
    longtail(p, 88, 156, 1.0, "black", "white")
    u = p("black")
    cypress(u, 290, 132, 70)
    tree(u, 134, 130, 13)


@city("SAN", "noon")
def _(p):
    p.orb(196, 70, 22, "red")
    skyline(p, "black", "yellow", 0, 140, 66, 100, 112, seed=65)
    p.water(108)
    p.ripples(196, "yellow", y=113, spread=36)
    p("black").poly([(186, 144), (214, 116), (252, 100), (290, 108), (318, 102), (318, 144)])
    lighthouse(p, 260, 102, 50)
    ground(p("yellow"), 142, 3)
    b = p("black")
    palm(b, 36, 164, 70, 8)
    s = p("red")                                        # surfboards stuck in the sand
    s.ell(98, 108, 112, 166)
    s = p("white")
    s.ell(120, 118, 133, 166)
    k = p("black")
    k.line([(105, 112), (105, 164)], 1.4)
    k.line([(126, 122), (126, 164)], 1.4)


@city("SBA", "coral")
def _(p):
    p.orb(66, 80, 22, "yellow")
    hills(p("blue"), 84, 16, 48, 2.2)
    g = p("white")                                     # the old mission
    g.rect(124, 96, 196, 136)
    g.poly([(122, 96), (160, 74), (198, 96)])
    for x in (110, 210):
        g.rect(x - 14, 72, x + 14, 136)
    r = p("red")
    for x in (110, 210):
        dome(r, x, 72, 14)
    r.poly([(122, 96), (160, 74), (198, 96), (198, 100), (160, 80), (122, 100)])
    k = p("black")
    arches(k, 138, 182, 108, 136, 3, v=255)
    for x in (103, 203):
        k.arch(x, 80, x + 14, 98, v=255)
    rows(p, 136, "green", "black", 160)
    t = p("black")
    palm(t, 34, 148, 82, 6)
    palm(t, 288, 148, 90, -6)


@city("SAF", "day")
def _(p):
    p.orb(68, 74, 17, "yellow")
    mesa(p("blue"), 196, 262, 66, 130, seed=24)
    g = p("red")                                       # adobe walls with round beam ends
    for x0, y0, x1 in ((56, 110, 126), (112, 90, 188), (176, 106, 250)):
        g.rect(x0, y0, x1, 148)
        for x in range(x0, x1 - 5, 18):
            g.disc(x + 9, y0, 6)
    k = p("black")
    for x in range(64, 248, 14):
        k.disc(x, 118 if x < 112 or x > 188 else 102, 2.4)
    a = p("blue")
    for x, y in ((70, 126), (100, 126), (128, 112), (160, 112), (198, 124), (226, 124)):
        a.rect(x, y, x + 12, y + 16)
    ground(p("yellow"), 146, 3)
    p("red").line([(134, 110), (134, 138)], 5)          # a string of chiles
    blooms(p("red"), 129, 139, 112, 140, 16, 3, seed=8)
    c = p("green")
    saguaro(c, 286, 158, 54)
    blooms(c, 14, 70, 146, 162, 24, 5, seed=25)


@city("SEA", "dusk")
def _(p):
    volcano(p, 84, 62, 120, "black", base=122)
    skyline(p, "black", "yellow", 92, 240, 80, 116, 130, seed=67)
    g = p("white")                                     # the Space Needle
    g.poly([(256, 130), (266, 72), (264, 48), (274, 48), (272, 72), (282, 130)])
    g.ell(244, 38, 294, 54)
    g.poly([(256, 40), (264, 30), (274, 30), (282, 40)])
    g.line([(269, 8), (269, 30)], 2)
    p("red").rect(246, 45, 292, 49)
    p.water(130)
    p.ripples(269, "white", y=135, spread=20)
    ferry(p, 118, 152, 1.2, "white", "black")


@city("EZE", "coral")
def _(p):
    p.orb(70, 62, 20, "yellow")
    g = p("black")                                      # the Obelisk behind La Boca's painted houses
    g.poly([(230, 110), (236, 22), (243, 8), (250, 22), (256, 110)])
    p("white").rect(240, 28, 246, 36)
    for x, w, top, wall_, roof in ((0, 46, 92, "yellow", "red"), (46, 40, 74, "blue", "black"),
                                   (86, 52, 98, "red", "green"), (138, 42, 82, "green", "red"),
                                   (180, 48, 100, "yellow", "blue"), (228, 40, 108, "red", "black"),
                                   (268, 50, 86, "blue", "red")):
        h = p(wall_)
        h.rect(x, top, x + w - 1, 146)
        p(roof).poly([(x - 2, top + 2), (x + 6, top - 9), (x + w - 6, top - 9), (x + w + 1, top + 2)])
        trim, pane = p("white"), p("black")
        for wy in range(top + 9, 118, 22):
            for wx in (x + 7, x + w - 17):
                trim.rect(wx - 2, wy - 2, wx + 11, wy + 15)
                pane.rect(wx, wy, wx + 9, wy + 13)
        p("black").arch(x + w / 2 - 6, 124, x + w / 2 + 6, 146, v=255)
    ground(p("black"), 146, 1)
    c = p("white")                                      # cobbles
    for y in (153, 161):
        for x in range(4 if y == 153 else 12, 318, 18):
            c.rect(x, y, x + 9, y + 2)
    lamp = p("black")
    lamp.line([(137, 166), (137, 92)], 3.4)             # between two houses, clear of their doors
    lamp.rect(131, 80, 143, 92)
    lamp.poly([(128, 80), (137, 73), (146, 80)])
    p("yellow").rect(133, 82, 141, 90)


@city("MDZ", "coral")
def _(p):
    mountain(p, 70, 56, 116, "blue", depth=26)
    mountain(p, 196, 42, 124, "blue", depth=32)
    mountain(p, 296, 70, 80, "blue", depth=20)
    rows(p, 118, "green", "black", 170)
    blooms(p("red"), 20, 110, 150, 166, 30, 3, seed=26)
    g = p("red")                                        # a glass of malbec
    g.poly([(258, 108), (290, 108), (286, 128), (274, 136), (262, 128)])
    w = p("white")
    w.line([(274, 134), (274, 160)], 3.4)
    w.line([(262, 162), (286, 162)], 3.4)
    w.line([(256, 94), (260, 112)], 2.2)
    w.line([(292, 94), (288, 112)], 2.2)


@city("AUA", "noon")
def _(p):
    p.orb(232, 80, 28, "red")
    p.water(120)
    p.ripples(232, "yellow", y=125, spread=32)
    ground(p("white"), 144, 4)
    t = p("black")                                      # the wind-bent divi-divi tree
    t.line([(72, 156), (78, 126), (100, 104), (126, 96)], 7)
    t.line([(84, 118), (106, 88), (142, 82)], 4)
    g = p("green")
    for x, y, w in ((90, 70, 90), (120, 82, 96), (104, 94, 72), (170, 72, 52)):
        g.poly([(x, y + 8), (x + w * .3, y), (x + w * .7, y + 1), (x + w, y + 11), (x + w * .6, y + 14),
                (x + w * .25, y + 13)], curve=True)
    c = p("green")
    saguaro(c, 286, 154, 56)
    saguaro(c, 304, 152, 34)


@city("CWB", "day")
def _(p):
    p.orb(70, 76, 18, "yellow")
    g = p("white")                                     # the botanical garden's glasshouse
    g.rect(96, 96, 228, 130)
    dome(g, 162, 96, 40)
    dome(g, 116, 100, 22, False)
    dome(g, 208, 100, 22, False)
    k = p("black")
    for x in range(100, 228, 10):
        k.line([(x, 104), (x, 128)], 1.2)
    k.line([(96, 108), (228, 108)], 1.2)
    for a in (-28, -14, 0, 14, 28):
        k.line([(162, 58), (162 + a, 96)], 1.2)
    ground(p("green"), 130, 2)
    w = p("white")
    w.poly([(150, 130), (174, 130), (206, H), (118, H)])
    blooms(p("red"), 40, 112, 142, 162, 40, 3, seed=27)
    blooms(p("yellow"), 214, 290, 142, 162, 40, 3, seed=28)
    a = p("black")                                      # araucaria pines
    for x, h in ((40, 82), (268, 96), (300, 64)):
        a.line([(x, 146), (x, 146 - h)], 3.4)
        for dy, w_ in ((0, 24), (12, 18), (23, 12)):
            a.line([(x - w_, 146 - h + dy - 6), (x - w_ * .6, 146 - h + dy + 3), (x, 146 - h + dy + 6),
                    (x + w_ * .6, 146 - h + dy + 3), (x + w_, 146 - h + dy - 6)], 3.4)


@city("SSA", "sunset")
def _(p):
    p.orb(84, 88, 30)
    p.water(116)
    p.ripples(84, "yellow", y=121, spread=34)
    lighthouse(p, 40, 140, 74)
    p("black").poly([(0, 140), (20, 134), (60, 136), (84, 152), (0, 160)])
    old_town(p, ("blue", "white", "green", "yellow", "red"), "black", "black", 112, 318, 138, (30, 52), seed=72)
    ground(p("black"), 140, 2)
    d = p("red")                                        # drums
    for x in (150, 182, 214):
        d.poly([(x - 11, 144), (x + 11, 144), (x + 7, 166), (x - 7, 166)])
        p("white").ell(x - 11, 140, x + 11, 148)


@city("GRU", "night")
def _(p):
    p.orb(72, 56, 13)
    skyline(p, "black", "yellow", 0, 318, 50, 104, 120, seed=73)
    g = p("white")                                     # the cable-stayed bridge
    g.poly([(196, 140), (212, 30), (222, 30), (210, 140)])
    g.poly([(250, 140), (222, 30), (232, 30), (264, 140)])
    for i in range(7):
        g.line([(218 - i, 40 + i * 8), (90 + i * 16, 124)], 1.2)
        g.line([(226 + i, 40 + i * 8), (318 - i * 8, 124)], 1.2)
    g.rect(0, 122, W, 127)
    p.water(134, "black")
    for x, c in ((20, "red"), (58, "green"), (96, "blue")):     # painted walls
        p(c).poly([(x, 134), (x + 26, 142), (x + 36, 170), (x - 4, 170)])
    p.ripples(236, "yellow", y=139, spread=50)


@city("BON", "noon")
def _(p):
    p.orb(206, 46, 19, "red")
    s = p("white")                                      # salt pyramids
    for x, w, h in ((196, 26, 36), (244, 34, 50), (296, 28, 38)):
        s.poly([(x - w, 130), (x, 130 - h), (x + w, 130)])
    p.water(128)
    flamingo(p, 66, 152, 1.25, 1)
    flamingo(p, 138, 158, .95, -1)
    flamingo(p, 262, 158, .8, -1)
    p.ripples(160, "white", y=146, spread=130)


@city("SCL", "sunset")
def _(p):
    p("blue").poly([(0, 112), (30, 74), (48, 84), (76, 40), (100, 66), (122, 54), (150, 86), (180, 48), (200, 68),
                    (226, 36), (252, 72), (276, 60), (318, 96), (318, 134), (0, 134)])
    s = p("white")
    for x, y in ((76, 40), (180, 48), (226, 36), (122, 54)):
        s.poly([(x, y), (x + 14, y + 18), (x + 6, y + 14), (x + 1, y + 23), (x - 6, y + 13), (x - 13, y + 17)])
    skyline(p, "black", "yellow", 0, 318, 102, 128, seed=75)
    g = p("black")                                     # the Costanera tower
    g.poly([(214, 140), (220, 30), (236, 30), (242, 140)])
    g.line([(222, 16), (222, 32)], 2)
    g.line([(234, 22), (234, 32)], 2)
    ground(p("black"), 140, 1)


@city("BAQ", "noon")
def _(p):
    p.orb(262, 48, 20, "red")
    old_town(p, ("red", "yellow", "blue", "green", "white"), "black", "black", 0, 318, 124, (24, 44), seed=92)
    cords = p("black")                                  # carnival bunting across the street
    for y0, y1, sag, shift in ((34, 52, 22, 0), (62, 44, 20, 2)):
        pts = [(-4 + 326 * t / 24, y0 + (y1 - y0) * t / 24 + sag * 4 * (t / 24) * (1 - t / 24)) for t in range(25)]
        cords.line(pts, 1.4)
        for i, (x, y) in enumerate(pts[1:-1]):
            p(("red", "white", "green", "black", "yellow")[(i + shift) % 5]).poly([(x - 5, y), (x + 5, y), (x, y + 12)])
    p.water(128)
    p.ripples(262, "yellow", y=134, spread=30)
    ferry(p, 112, 148, 1.25, "white", "red")
    canoe(p("black"), 238, 156, 1.1)
    t = p("black")
    palm(t, 24, 170, 72, 10)
    palm(t, 300, 170, 80, -10)


@city("BOG", "dawn")
def _(p):
    p.orb(68, 62, 18, "red")
    p("green").poly([(40, 130), (110, 92), (150, 74), (204, 46), (226, 44), (262, 70), (318, 92), (318, 130)])
    g = p("white")                                      # the church on Monserrate
    g.rect(200, 30, 232, 46)
    spire(g, 207, 46, 34, 9)
    cable_car(p, 92, 116, 204, 46, (.35,), "black", "red")
    old_town(p, ("red", "yellow", "white", "blue"), "black", "black", 0, 318, 146, (18, 34), seed=76)
    ground(p("black"), 148, 2)


@city("CLO", "sunset")
def _(p):
    p.orb(88, 86, 32)
    p("green").poly([(130, 146), (188, 90), (214, 66), (244, 68), (276, 94), (318, 110), (318, 146)])
    g = p("white")                                      # Cristo Rey on the hill
    g.poly([(224, 66), (226, 42), (206, 36), (207, 32), (227, 33), (228, 30), (232, 30), (233, 33), (253, 32),
            (254, 36), (234, 42), (236, 66)])
    g.disc(230, 26, 4)
    ground(p("black"), 146, 2)
    t = p("black")
    palm(t, 288, 160, 72, -6)
    for x, f in ((108, 1), (142, -1)):                  # salsa dancers
        t.disc(x, 100, 5.5)
        t.poly([(x - 6, 107), (x + 6, 107), (x + 5, 126), (x - 5, 126)])
        t.line([(x - 2, 124), (x - 6 * f, 150)], 4)
        t.line([(x + 2, 124), (x + 10 * f, 146)], 4)
        t.line([(x, 110), (x + 17 * f, 100), (125, 88)], 3)
    p("red").poly([(137, 120), (147, 120), (164, 142), (148, 138), (138, 144)])


@city("CTG", "coral")
def _(p):
    p.orb(250, 50, 22, "yellow")
    old_town(p, ("yellow", "blue", "red", "green"), "red", "black", 0, 318, 110, (24, 44), seed=78)
    g = p("yellow")                                     # the cathedral tower
    square_tower(g, 156, 110, 60, 24, "tiers")
    p("red").arch(150, 58, 162, 76, v=255)
    wall(p("black"), [(-6, 118), (80, 114), (170, 120), (260, 114), (324, 118)], 26)
    w = p("black")
    for x in (50, 210):
        w.ell(x - 12, 100, x + 12, 122)
    blooms(p("red"), 4, 44, 66, 100, 34, 4, seed=29)
    p.water(140)
    p.ripples(160, "white", y=145, spread=120)
    sailboat(p, 262, 156, .8)


@city("MDE", "noon")
def _(p):
    p.orb(252, 40, 16, "red")
    hills(p("green"), 80, 22, 52, 3)
    old_town(p, ("red", "white"), "black", "black", 0, 318, 118, (8, 16), seed=79)
    hills(p("green"), 132, 14, 44, 1)
    cable_car(p, -4, 30, 322, 84, (.22, .52, .82), "black", "red")
    g = p("black")
    for x, y in ((150, 140), (300, 140)):
        g.line([(x, y), (x, 56 if x == 150 else 80)], 3)
    g = p("black")
    ground(g, 154, 3)
    for i, c in enumerate(("red", "yellow", "white", "red", "yellow", "white", "red")):
        blooms(p(c), 12 + i * 44, 36 + i * 44, 144, 162, 12, 4, seed=80 + i)


@city("CUR", "day")
def _(p):
    p.orb(68, 38, 15, "yellow")
    old_town(p, ("red", "yellow", "blue", "green", "yellow", "red"), "white", "white", 2, 316, 124, (36, 60), seed=82,
             step=True)
    p.water(128)
    b = p("black")                                      # the floating bridge
    b.rect(0, 142, 318, 147)
    for x in range(8, 318, 36):
        b.ell(x, 143, x + 26, 155)
    for x in range(20, 318, 36):
        b.line([(x, 142), (x, 130)], 1.6)
    b.line([(0, 130), (318, 130)], 1.2)
    p.ripples(160, "yellow", y=158, spread=140)


@city("GYE", "sunset")
def _(p):
    p.orb(84, 80, 28)
    p("black").poly([(150, 140), (196, 96), (226, 84), (252, 90), (286, 116), (318, 122), (318, 140)])
    old_town(p, ("yellow", "blue", "red", "white", "green"), "black", "black", 196, 280, 112, (8, 18), seed=84)
    lighthouse(p, 236, 90, 38, "white", "blue")
    p.water(134)
    p.ripples(84, "yellow", y=139, spread=34)
    i = p("green")                                      # an iguana on the riverfront
    i.poly([(30, 152), (48, 142), (74, 136), (98, 140), (112, 134), (128, 138), (126, 146), (108, 148), (90, 152),
            (60, 154), (20, 166), (6, 164)])
    for x in range(56, 100, 7):
        i.poly([(x, 138), (x + 3, 130), (x + 6, 138)])
    for a, b in (((66, 150), (58, 164)), ((96, 148), (104, 162))):
        i.line([a, b, (b[0] + 8, b[1] + 1)], 3.6)
    p("black").disc(116, 139, 2)
    p("black").poly([(0, 160), (140, 160), (150, H), (0, H)])
    sailboat(p, 196, 156, .8)


@city("UIO", "day")
def _(p):
    volcano(p, 222, 34, 130, "blue", base=130)
    p.orb(68, 72, 17, "yellow")
    g = p("yellow")                                     # colonial church towers
    g.rect(76, 96, 158, 140)
    for x in (80, 154):
        square_tower(g, x, 140, 70, 18, "none")
    r = p("red")
    for x in (80, 154):
        dome(r, x, 70, 10)
    r.poly([(90, 96), (117, 78), (144, 96)])
    k = p("black")
    k.arch(106, 112, 128, 140, v=255)
    for x in (75, 149):
        k.arch(x, 80, x + 10, 96, v=255)
    old_town(p, ("white", "yellow", "red"), "red", "black", 0, 318, 156, (10, 22), seed=85)
    ground(p("black"), 156, 1)


@city("GEO", "noon")
def _(p):
    g = p("green")                                      # Kaieteur Falls
    g.poly([(0, 66), (60, 54), (118, 60), (124, 80), (118, 150), (0, 150)])
    g.poly([(318, 58), (250, 52), (196, 62), (192, 90), (200, 150), (318, 150)])
    w = p("white")
    w.poly([(118, 60), (196, 62), (192, 90), (204, 146), (110, 146), (122, 92)])
    k = p("blue")
    for x, y in ((134, 70), (150, 90), (166, 64), (178, 100), (142, 108)):
        k.line([(x, y), (x + 1, y + 36)], 2)
    s = p("white")
    for x, y, r in ((116, 140, 13), (138, 146, 15), (164, 142, 16), (190, 146, 14), (206, 140, 10)):
        s.disc(x, y, r)
    p.water(150)
    t = p("black")
    palm(t, 34, 170, 78, 10)
    palm(t, 286, 170, 90, -12)
    f = p("red")                                        # a macaw
    f.poly([(232, 44), (244, 38), (252, 44), (250, 58), (262, 82), (246, 66), (236, 58)])
    p("blue").poly([(236, 48), (214, 36), (222, 56), (240, 58)])
    p("yellow").poly([(249, 40), (258, 44), (252, 49)])


@city("CUZ", "dawn")
def _(p):
    p.orb(262, 44, 18, "red")
    p("blue").poly([(0, 122), (40, 70), (74, 96), (118, 52), (164, 110), (214, 84), (252, 96), (318, 76), (318, 134),
                    (0, 134)])
    g = p("green")                                      # Machu Picchu's peak and terraces
    g.poly([(100, 150), (138, 96), (156, 40), (170, 30), (182, 46), (192, 78), (206, 86), (232, 150)])
    terraces(p, ("green", "black"), 128)
    w = p("white")
    for x, y in ((106, 118), (132, 122), (160, 116), (188, 126), (214, 120)):
        w.rect(x, y, x + 18, y + 10)
        w.poly([(x, y), (x + 9, y - 7), (x + 18, y)])
    k = p("black")
    for x in (111, 137, 165, 193, 219):
        k.rect(x, 122 + (x % 7), x + 4, 128 + (x % 7))
    llama(p("black"), 52, 158, 1.15)


@city("LIM", "sunset")
def _(p):
    p.orb(92, 90, 36)
    p.water(120)
    p.ripples(92, "yellow", y=125, spread=40)
    g = p("black")                                      # Miraflores cliffs and a paraglider
    g.poly([(150, H), (164, 138), (172, 108), (188, 100), (318, 92), (318, H)])
    a = p("red")
    for x in (180, 204, 236, 262, 298):
        a.line([(x, 112), (x - 6, 164)], 2.4)
    skyline(p, "black", "yellow", 236, 318, 56, 80, 92, seed=86)
    lighthouse(p, 204, 102, 46)
    w = p("white")
    w.poly(_curve_shell(70, 34, 44))
    w.poly(_curve_shell(70, 24, 46), v=0)
    k = p("black")
    for x in (38, 58, 82, 102):
        k.line([(x, 43), (70, 68)], 1)
    k.disc(70, 70, 3.5)
    k.line([(70, 72), (78, 78)], 3)


@city("MVD", "coral")
def _(p):
    p.orb(84, 90, 34, "yellow")
    skyline(p, "blue", "white", 180, 318, 72, 112, 124, seed=87)
    g = p("blue")                                       # the Palacio Salvo
    g.rect(214, 58, 244, 124)
    g.rect(220, 42, 238, 58)
    dome(g, 229, 42, 9)
    p.water(120)
    p.ripples(84, "yellow", y=125, spread=36)
    r = p("white")                                      # the rambla
    r.poly([(0, 154), (120, 142), (318, 148), (318, H), (0, H)])
    k = p("black")
    k.line([(0, 148), (120, 136), (318, 142)], 2.4)
    for x in range(12, 318, 26):
        k.line([(x, 146 - (10 if 60 < x < 180 else 4)), (x, 154)], 1.6)
    person(p("black"), 150, 164, 1.1)
    d = p("red")                                        # a candombe drum
    d.poly([(166, 140), (186, 140), (190, 152), (182, 166), (170, 166), (162, 152)])
    p("white").ell(166, 136, 186, 144)


# ---- the rest of Asia, and the islands ----
@city("KIX", "sunset")
def _(p):
    p.orb(74, 78, 26)
    g = p("black")                                     # Osaka Castle
    g.poly([(108, 140), (118, 112), (226, 112), (236, 140)])
    for w, y in ((96, 112), (74, 90), (54, 68), (36, 48)):
        g.rect(172 - w * .36, y - 14, 172 + w * .36, y)
        tier_roof(g, 172, y - 12, w, 13)
    y_ = p("yellow")
    for yy, n in ((100, 5), (78, 4), (56, 3), (38, 2)):
        for i in range(n):
            y_.rect(172 - n * 6 + i * 12 + 3, yy, 172 - n * 6 + i * 12 + 8, yy + 7)
    p.water(138)
    p.ripples(172, "yellow", y=143, spread=50)
    blooms(p("red"), 258, 318, 90, 136, 80, 4, seed=30)
    t = p("black")
    t.line([(296, 170), (290, 118), (270, 104)], 5)
    t.line([(292, 130), (312, 108)], 3)


@city("CNX", "night")
def _(p):
    hills(p("black"), 110, 14, 36, 2)
    g = p("yellow")                                     # a golden chedi under sky lanterns
    g.rect(122, 130, 198, 142)
    g.rect(132, 118, 188, 130)
    g.poly([(138, 118), (146, 84), (174, 84), (182, 118)])
    g.poly([(150, 86), (160, 40), (170, 86)])
    g.line([(160, 26), (160, 44)], 2.4)
    k = p("red")
    k.rect(138, 114, 182, 118)
    k.rect(146, 84, 174, 88)
    for x, y, r in ((68, 66, 9), (100, 36, 6), (238, 52, 10), (272, 84, 7), (214, 24, 5), (40, 98, 6), (292, 34, 6)):
        p("white").poly([(x - r * .8, y - r), (x + r * .8, y - r), (x + r, y + r * .7), (x - r, y + r * .7)])
        p("red").disc(x, y + r * .7, r * .5)
    ground(p("black"), 142, 2)
    elephant(p("red"), 250, 160, .65)


@city("KTM", "day")
def _(p):
    mountain(p, 76, 60, 104, "blue", depth=30)
    mountain(p, 250, 48, 112, "blue", depth=38)
    g = p("white")                                      # the Boudhanath stupa
    g.rect(92, 130, 232, 142)
    dome(g, 162, 130, 52, False)
    y_ = p("yellow")
    y_.rect(146, 62, 178, 82)
    y_.poly([(148, 62), (162, 26), (176, 62)])
    y_.line([(162, 14), (162, 30)], 2.4)
    k = p("black")
    k.ell(150, 68, 160, 74)
    k.ell(164, 68, 174, 74)
    for i in range(4):
        k.line([(153 + i * 3, 56 - i * 8), (171 - i * 3, 56 - i * 8)], 1.6)
    for x0, x1 in ((162, 6), (162, 314)):               # prayer flags
        k.line([(x0, 28), (x1, 112)], 1)
        for i in range(1, 10):
            x, y = x0 + (x1 - x0) * i / 10, 28 + 84 * i / 10
            p(("blue", "white", "red", "green", "yellow")[i % 5]).rect(x - 4, y + 1, x + 4, y + 10)
    old_town(p, ("red",), "black", "yellow", 0, 90, 152, (16, 28), seed=88)
    old_town(p, ("red",), "black", "yellow", 236, 318, 152, (16, 28), seed=89)
    ground(p("black"), 144, 2)


@city("BJL", "noon")
def _(p):
    p.orb(64, 66, 22, "red")
    g = p("white")                                      # Arch 22
    g.rect(108, 56, 226, 72)
    g.poly([(128, 56), (167, 36), (206, 56)])
    for x in (112, 130, 192, 210):
        g.rect(x, 72, x + 12, 138)
    for x in (108, 188):
        g.rect(x, 130, x + 38, 140)
    k = p("black")
    k.rect(108, 70, 226, 73)
    for x in (112, 130, 192, 210):
        k.line([(x + 6, 76), (x + 6, 128)], 1.4)
    ground(p("green"), 138, 1)
    t = p("black")
    palm(t, 70, 142, 62, 8)
    palm(t, 268, 142, 76, -10)
    palm(t, 296, 142, 52, 4)
    p.water(146)
    for x, y, hull, stripe in ((86, 156, "black", "yellow"), (222, 160, "red", "white")):   # painted pirogues
        p(hull).poly([(x - 54, y - 12), (x - 34, y - 3), (x + 34, y - 3), (x + 54, y - 14), (x + 36, y + 7),
                      (x - 36, y + 7)])
        p(stripe).rect(x - 33, y, x + 34, y + 3)
    p.ripples(160, "white", y=150, spread=24)


@city("FLW", "noon")
def _(p):
    p.orb(70, 46, 17, "red")
    p("green").poly([(0, 110), (0, 84), (44, 62), (84, 78), (136, 40), (182, 76), (214, 66), (266, 34), (318, 62),
                     (318, 130), (0, 130)])
    w = p("white")                                      # waterfalls
    for x, y, h in ((134, 48, 66), (262, 42, 72)):
        w.poly([(x, y), (x + 5, y), (x + 9, y + h), (x - 5, y + h)])
        w.ell(x - 13, y + h - 5, x + 17, y + h + 7)
    ground(p("green"), 112, 3)
    old_town(p, ("white",), "red", "black", 168, 232, 120, (10, 15), seed=90)
    p("black").line([(0, 122), (318, 122)], 2)
    ground(p("green"), 124, 1)
    p("white").poly([(186, 122), (196, 122), (236, H), (92, H)])     # the road between the hedges
    leaves = p("black")
    heads = [(150, 130, 8), (118, 139, 12), (72, 151, 18), (18, 162, 22),
             (228, 130, 8), (254, 140, 12), (284, 152, 18), (322, 162, 22)]
    for x, y, r in heads:                                # hydrangeas, big enough to read as flower heads
        for side in (-1, 1):
            leaves.poly([(x, y + r * .6), (x + side * r * 1.5, y + r * .2), (x + side * r * .7, y + r)], curve=True)
    for x, y, r in heads:
        p("blue").disc(x, y, r + 1)
        petals = p("white")
        for i in range(int(r * 1.3)):
            a, q = i * 2.4, r * .82 * math.sqrt((i + .5) / int(r * 1.3))
            cx, cy, d = x + math.cos(a) * q, y + math.sin(a) * q, max(1.6, r * .13)
            petals.poly([(cx - d, cy), (cx, cy - d), (cx + d, cy), (cx, cy + d)])

