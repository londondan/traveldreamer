"""Screen-print poster art: flat panel colours, solid silhouettes, no outlines, no dithering.

A city listed in CITIES gets its own hand-composed picture in place of the recipe in content/scenes.txt.
Each picture is a striped sky, one big sun or moon, a far layer in one colour and a near silhouette with an
accurate outline. Shapes are drawn at four times the size and cut to hard edges, so curves stay true.
The top left 44 x 44 pixels hold the destination number, so nothing that matters goes there.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw

from .palette import PAL

W, H, S = 318, 170, 4
BLACK, WHITE, RED, YELLOW, GREEN, BLUE = (PAL[n] for n in ("black", "white", "red", "yellow", "green", "blue"))


def _smooth(pts, n=8):
    """A closed Catmull-Rom curve through the points; repeat a point to make a sharp corner there."""
    out, count = [], len(pts)
    for i in range(count):
        p0, p1, p2, p3 = (pts[(i + k - 1) % count] for k in range(4))
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                   + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out


def _curve(a, c, b, n=16):
    """Points along a quadratic curve from a to b, pulled towards c."""
    return [tuple((1 - t) ** 2 * a[i] + 2 * (1 - t) * t * c[i] + t * t * b[i] for i in (0, 1))
            for t in (k / n for k in range(n + 1))]


class Shape:
    """One colour's worth of silhouette. v=0 cuts a hole."""

    def __init__(self):
        self.m = Image.new("L", (W * S, H * S), 0)
        self.d = ImageDraw.Draw(self.m)

    def poly(self, pts, curve=False, v=255):
        self.d.polygon([(x * S, y * S) for x, y in (_smooth(pts) if curve else pts)], fill=v)

    def rect(self, x0, y0, x1, y1, v=255):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v=v)

    def line(self, pts, w, v=255):
        self.d.line([(x * S, y * S) for x, y in pts], fill=v, width=int(w * S), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.ell(x - w / 2, y - w / 2, x + w / 2, y + w / 2, v)

    def ell(self, x0, y0, x1, y1, v=255):
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=v)

    def disc(self, x, y, r, v=255):
        self.ell(x - r, y - r, x + r, y + r, v)

    def arch(self, x0, y0, x1, y1, v=0):
        """An upright opening with a round top."""
        r = (x1 - x0) / 2
        self.disc(x0 + r, y0 + r, r, v)
        self.rect(x0, y0 + r, x1, y1, v)

    def paint(self, img, colour):
        box = self.m.getbbox()                         # shrink only the part drawn on: the Zero is slow
        if not box:
            return
        x0, y0, x1, y1 = box[0] // S, box[1] // S, -(-box[2] // S), -(-box[3] // S)
        part = self.m.crop((x0 * S, y0 * S, x1 * S, y1 * S)).resize((x1 - x0, y1 - y0), Image.BOX)
        img.paste(colour, (x0, y0, x1, y1), part.point(lambda p: 255 if p > 110 else 0))


# ---- skies ----
def _bands(img, y0, y1, upper, lower, n):
    """From upper to lower: stripes of the lower colour that grow thicker towards y1."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, y0, W, y1 - 1], fill=upper)
    step = (y1 - y0) / n
    for i in range(n):
        t = max(1, round(step * (i + 1) / (n + 1)))
        end = int(y0 + step * (i + 1))
        d.rectangle([0, end - t, W, end - 1], fill=lower)


def _sky(top, bottom, start=40, end=92):
    img = Image.new("RGB", (W, H), bottom)
    ImageDraw.Draw(img).rectangle([0, 0, W, start], fill=top)
    _bands(img, start, end, top, bottom, 7)
    return img


def _disc(img, x, y, r, colour):
    s = Shape()
    s.disc(x, y, r)
    s.paint(img, colour)


def _stars(img, seed, count, y_max):
    d, r = ImageDraw.Draw(img), random.Random(seed)
    for _ in range(count):
        x, y, k = r.randint(48, W - 4), r.randint(4, y_max), r.choice((0, 0, 1))
        d.rectangle([x, y, x + k, y + k], fill=WHITE)


def _water(img, y, colour):
    ImageDraw.Draw(img).rectangle([0, y, W, H], fill=colour)


def _ripples(img, colour, y0, cx, spread, seed):
    """The broken reflection of a light on water."""
    d, r = ImageDraw.Draw(img), random.Random(seed)
    for y in range(y0, H, 3):
        w = spread * (1 - (y - y0) / (H - y0) * .5)
        for _ in range(3):
            x, n = cx + r.uniform(-w, w), r.uniform(5, 24)
            d.line([x - n / 2, y, x + n / 2, y], fill=colour, width=1)


# ---- shared things ----
def _ridge(s, y, amp, seed, step=30):
    r = random.Random(seed)
    s.poly([(x, y + r.uniform(-amp, amp)) for x in range(0, W + step, step)] + [(W, H), (0, H)])


def _grass(s, y, seed):
    r = random.Random(seed)
    s.poly([(0, H), (0, y)] + [(x, y + 2 * math.sin(x / 40)) for x in range(0, W + 9, 9)] + [(W, H)])
    for x in range(0, W, 3):
        t = y + 2 * math.sin(x / 40)
        s.poly([(x - 1.5, t + 2), (x + r.uniform(-3, 3), t - r.uniform(3, 9)), (x + 1.5, t + 2)])


def _giraffe(s, ox, oy, k):
    """Facing right; (ox, oy) is the ground under the tail."""
    def at(pts):
        return [(ox + x * k, oy + y * k) for x, y in pts]
    s.poly(at([(2, -58), (10, -66), (24, -70), (34, -76), (46, -94), (56, -118), (60, -126), (57, -130), (62, -131),
               (66, -134), (70, -131), (76, -128), (86, -121), (87, -117), (83, -115), (74, -118), (68, -117),
               (64, -108), (58, -90), (54, -72), (54, -60), (50, -52), (40, -50), (26, -50), (14, -48), (6, -50)]),
           curve=True)
    for leg in ([(7, -56), (16, -56), (12, -36), (11, -28), (8, -14), (8, 0), (4, 0), (5, -15), (6, -29), (5, -38)],
                [(16, -54), (24, -54), (21, -36), (20, -28), (21, -12), (23, -1), (19, -1), (17, -13), (16, -28),
                 (15, -38)],
                [(40, -60), (50, -62), (46, -40), (46, -28), (46, -14), (47, 0), (43, 0), (42, -14), (41, -28),
                 (40, -40)],
                [(46, -60), (54, -64), (53, -42), (55, -30), (59, -15), (63, -2), (59, -1), (54, -14), (50, -29),
                 (47, -42)]):
        s.poly(at(leg))
    s.line(at([(3, -60), (-3, -48), (-4, -34)]), 1.6 * k)
    s.poly(at([(-4, -37), (-1, -27), (-4, -22), (-8, -28)]), curve=True)
    for x in (61, 66):
        s.line(at([(x, -130), (x - 1, -139)]), 1.7 * k)
        s.disc(ox + (x - 1) * k, oy - 140 * k, 2 * k)
    s.poly(at([(60, -130), (50, -135), (58, -126)]))


def _acacia(s, cx, ground, k):
    r = random.Random(4)

    def at(pts):
        return [(cx + x * k, ground + y * k) for x, y in pts]
    s.line(at([(0, 0), (-1, -30), (-12, -52), (-30, -68)]), 5 * k)
    s.line(at([(-1, -30), (12, -56), (30, -70)]), 3.5 * k)
    s.line(at([(-12, -52), (-6, -72)]), 2.5 * k)
    s.line(at([(12, -56), (8, -74)]), 2 * k)
    for x, y, w, h in ((-34, -72, 30, 7), (26, -75, 34, 8), (-4, -81, 32, 8)):
        for _ in range(70):
            a, q = r.uniform(0, 6.29), r.random() ** .5
            px, py, b = x + math.cos(a) * w * q, y + math.sin(a) * h * q * .8, r.uniform(2.5, 5)
            (x0, y0), (x1, y1) = at([(px - b * 1.5, py - b * .6), (px + b * 1.5, py + b * .6)])
            s.ell(x0, y0, x1, y1)


def _camel(s, ox, oy, k):
    """A dromedary walking left, with a rider; (ox, oy) is the ground under its chest."""
    def at(pts):
        return [(ox + x * k, oy + y * k) for x, y in pts]
    s.poly(at([(-18, -44), (-17, -47), (-10, -48), (-6, -44), (-2, -36), (2, -32), (8, -36), (16, -46), (24, -50),
               (32, -44), (40, -36), (44, -28), (40, -22), (28, -20), (12, -20), (4, -22), (-4, -28), (-9, -38),
               (-14, -40), (-19, -41)]), curve=True)
    for leg in ([(5, -22), (6, -10), (2, 0)], [(10, -22), (13, -11), (14, 0)], [(32, -22), (31, -11), (26, 0)],
                [(38, -24), (42, -12), (41, 0)]):
        s.line(at(leg), 3.4 * k)
    s.line(at([(43, -30), (47, -18)]), 1.5 * k)
    s.poly(at([(19, -48), (21, -62), (27, -62), (30, -47)]))
    s.disc(ox + 23 * k, oy - 66 * k, 4 * k)


# ---- cities ----
def _nairobi():
    img = _sky(RED, YELLOW)
    _disc(img, 196, 108, 47, WHITE)
    far = Shape()
    _ridge(far, 126, 4, 3)
    far.paint(img, RED)
    near = Shape()
    _grass(near, 148, 1)
    _acacia(near, 70, 150, 1.12)
    _giraffe(near, 172, 152, .95)
    _giraffe(near, 250, 147, .52)
    near.paint(img, BLACK)
    return img


def _rio():
    img = _sky(BLUE, WHITE, 52, 108)
    _disc(img, 96, 80, 27, YELLOW)
    far = Shape()
    far.poly([(12, 136), (12, 136), (24, 118), (36, 110), (48, 116), (64, 134), (76, 108), (86, 84), (98, 71),
              (110, 72), (119, 84), (124, 108), (132, 126), (146, 136), (146, 136)], curve=True)
    far.paint(img, GREEN)
    hill = Shape()
    hill.poly([(106, 136), (144, 120), (166, 114), (184, 92), (198, 68), (205, 62), (223, 62), (227, 72), (232, 96),
               (248, 108), (276, 116), (318, 128), (318, 136)])
    hill.paint(img, BLACK)
    statue = Shape()
    statue.poly([(208, 56), (209, 37), (210, 26), (206, 24), (196, 26), (184, 21), (179, 22), (177, 19), (181, 17),
                 (198, 16), (210, 15), (212, 14), (216, 14), (218, 15), (230, 16), (247, 17), (251, 19), (249, 22),
                 (244, 21), (232, 26), (222, 24), (218, 26), (219, 37), (220, 56)])
    statue.disc(214, 10, 3.6)
    statue.rect(207, 55, 221, 63)
    statue.paint(img, WHITE)
    _water(img, 134, BLUE)
    _ripples(img, WHITE, 138, 96, 34, 8)
    sails, hulls = Shape(), Shape()
    for x, y, k in ((236, 160, 1.0), (282, 148, .6)):
        sails.poly([(x, y - 30 * k), (x, y - 4 * k), (x - 15 * k, y - 4 * k)])
        sails.poly([(x + 3 * k, y - 23 * k), (x + 3 * k, y - 4 * k), (x + 14 * k, y - 4 * k)])
        hulls.poly([(x - 19 * k, y - 2 * k), (x + 19 * k, y - 2 * k), (x + 11 * k, y + 5 * k), (x - 12 * k, y + 5 * k)])
    sails.paint(img, WHITE)
    hulls.paint(img, BLACK)
    return img


def _paris():
    img = _sky(BLACK, BLUE, 30, 100)
    _stars(img, 7, 34, 78)
    _disc(img, 258, 40, 17, WHITE)
    tower = Shape()
    right = [(160.5, 6), (162, 24), (163, 46), (166, 72), (170, 94), (176, 112), (185, 132), (198, 150)]
    tower.poly(right + [(318 - x, y) for x, y in reversed(right)])
    tower.arch(141, 124, 177, 180)
    tower.poly([(152, 103), (159, 82), (166, 103)], v=0)
    tower.poly([(156.5, 68), (159, 46), (161.5, 68)], v=0)
    for y, half in ((74, 11), (106, 20), (124, 26)):
        tower.rect(159 - half, y, 159 + half, y + 4)
    tower.line([(159, 2), (159, 10)], 1.6)
    tower.paint(img, YELLOW)
    city, lit, r = Shape(), Shape(), random.Random(11)
    x = 0
    while x < W:
        w, top = r.randint(20, 34), r.randint(138, 148)
        city.rect(x, top, x + w, H)
        city.poly([(x, top), (x + 4, top - 7), (x + w - 4, top - 7), (x + w, top)])
        city.rect(x + 6, top - 12, x + 9, top - 6)
        for wx in range(x + 4, x + w - 3, 7):
            if r.random() < .45:
                lit.rect(wx, top + 6, wx + 2.5, top + 11)
        x += w
    city.paint(img, BLACK)
    lit.paint(img, YELLOW)
    return img


def _tokyo():
    img = _sky(YELLOW, WHITE, 36, 100)
    _disc(img, 248, 50, 30, RED)
    fuji = Shape()
    slope = [(0, 136), (44, 122), (86, 98), (112, 70), (128, 50), (134, 46), (142, 50), (150, 45), (160, 48), (168, 46),
             (174, 52), (192, 72), (220, 100), (262, 124), (318, 136)]
    fuji.poly(slope)
    fuji.paint(img, BLUE)
    snow = Shape()
    snow.poly([(122, 58), (128, 50), (134, 46), (142, 50), (150, 45), (160, 48), (168, 46), (174, 52), (184, 63),
               (176, 66), (171, 61), (167, 78), (158, 64), (151, 84), (145, 66), (136, 76), (132, 62)])
    snow.paint(img, WHITE)
    _water(img, 134, BLUE)
    _ripples(img, WHITE, 137, 180, 70, 3)
    near = Shape()
    for x in (48, 92):
        near.poly([(x, 88), (x + 7, 88), (x + 9, 160), (x - 2, 160)])
    near.poly([(26, 77), (44, 80), (73, 81), (102, 80), (121, 76), (119, 86), (101, 89), (45, 89), (28, 87)])
    near.rect(40, 98, 107, 103)
    near.rect(71, 89, 76, 98)
    near.poly([(0, 148), (26, 154), (70, 160), (112, 170), (0, 170)])
    near.paint(img, BLACK)
    blossom, r = Shape(), random.Random(5)
    for _ in range(130):
        x, y = r.gauss(300, 17), r.gauss(108, 12)
        blossom.disc(x, y, r.uniform(1.5, 3.5))
    branch = Shape()
    branch.line([(318, 170), (306, 138), (302, 116), (284, 104)], 4)
    branch.line([(304, 126), (316, 104)], 2.5)
    branch.paint(img, BLACK)
    blossom.paint(img, RED)
    return img


def _cairo():
    img = _sky(RED, YELLOW)
    _disc(img, 92, 90, 40, WHITE)
    far = Shape()
    far.poly([(126, 140), (202, 58), (278, 140)])
    far.poly([(228, 140), (284, 80), (340, 140)])
    far.paint(img, RED)
    shade = Shape()
    shade.poly([(202, 58), (278, 140), (222, 140)])
    shade.poly([(284, 80), (340, 140), (299, 140)])
    shade.paint(img, BLACK)
    near = Shape()
    near.poly([(0, H), (0, 142), (50, 134), (104, 142), (170, 154), (236, 146), (318, 152), (318, H)], curve=False)
    _camel(near, 40, 140, 1.05)
    _camel(near, 114, 148, .9)
    near.paint(img, BLACK)
    return img


def _san_francisco():
    img = _sky(YELLOW, WHITE, 40, 104)
    _disc(img, 160, 92, 28, RED)
    far = Shape()
    far.poly([(0, 118), (30, 104), (62, 112), (96, 132), (222, 132), (262, 108), (296, 100), (318, 106), (318, 140),
              (0, 140)])
    far.paint(img, BLUE)
    _water(img, 134, BLUE)
    bridge = Shape()
    towers, deck = (92, 238), 112

    def cable(xa, ya, xb, yb, sag):
        pts = [(xa + (xb - xa) * t / 30, ya + (yb - ya) * t / 30 + sag * 4 * (t / 30) * (1 - t / 30))
               for t in range(31)]
        bridge.line(pts, 2.6)
        for x, y in pts[2:-1:3]:
            bridge.line([(x, y), (x, deck)], 1.3)

    cable(towers[0], 30, towers[1], 30, 72)
    cable(-10, deck - 6, towers[0], 30, 12)
    cable(towers[1], 30, W + 10, deck - 6, 12)
    bridge.rect(0, deck, W, deck + 6)
    for x in towers:
        for side in (-1, 1):
            bridge.poly([(x + side * 3, 26), (x + side * 8, 26), (x + side * 11, 152), (x + side * 4, 152)])
        for y in (28, 50, 74, 96, 124):
            bridge.rect(x - 7, y, x + 7, y + 5)
    bridge.paint(img, RED)
    fog = Shape()
    for x, y, w in ((-20, 122, 120), (60, 128, 90), (176, 123, 70), (250, 129, 90)):
        fog.ell(x, y, x + w, y + 9)
    fog.paint(img, WHITE)
    _ripples(img, WHITE, 146, 160, 60, 2)
    boat = Shape()
    boat.poly([(262, 153), (262, 132), (246, 153)])
    boat.poly([(265, 153), (265, 138), (276, 153)])
    boat.poly([(242, 156), (282, 156), (274, 162), (250, 162)])
    boat.paint(img, BLACK)
    return img


def _sydney():
    img = _sky(BLUE, WHITE, 62, 116)
    _disc(img, 70, 74, 20, YELLOW)
    bridge = Shape()
    top = [(x, 122 - 62 * math.sin(math.pi * x / 156)) for x in range(0, 157, 6)]
    low = [(x, 122 - 44 * math.sin(math.pi * (x - 10) / 136)) for x in range(10, 147, 6)]
    bridge.line(top, 3)
    bridge.line(low, 2.4)
    for i, (x, y) in enumerate(low[:-1]):
        bridge.line([(x, y), (x + 3, 122 - 62 * math.sin(math.pi * (x + 3) / 156)), (low[i + 1])], 1.3)
        bridge.line([(x, y), (x, 122)], 1.3)
    bridge.rect(0, 121, 170, 126)
    for x in (2, 150):
        bridge.rect(x, 100, x + 12, 138)
    bridge.paint(img, BLACK)
    _water(img, 134, BLUE)
    base = Shape()
    base.poly([(142, 148), (150, 134), (312, 134), (318, 148)])
    base.paint(img, BLACK)
    # each shell: back foot, peak, front foot. The long back edge is strongly curved, the front edge nearly upright.
    for back, peak, front in (((176, 134), (236, 48), (232, 134)), ((156, 134), (204, 70), (206, 134)),
                              ((142, 134), (178, 94), (184, 134)), ((304, 134), (258, 72), (262, 134)),
                              ((262, 134), (298, 90), (294, 134)), ((318, 134), (290, 106), (292, 134))):
        ctrl = (back[0] + (peak[0] - back[0]) * .12, peak[1] + (back[1] - peak[1]) * .22)
        nose = (front[0] + (peak[0] - front[0]) * .25 + (5 if peak[0] > back[0] else -5), (front[1] + peak[1]) / 2)
        edge = _curve(back, ctrl, peak) + _curve(peak, nose, front)
        gap = Shape()
        gap.line(edge, 3.4)
        gap.paint(img, BLUE)
        sail = Shape()
        sail.poly(edge)
        sail.paint(img, WHITE)
    _ripples(img, WHITE, 152, 228, 62, 9)
    return img


def _reykjavik():
    img = _sky(BLACK, BLUE, 30, 110)
    _stars(img, 13, 40, 90)
    aurora = Shape()
    for base, height, phase in ((34, 22, .4), (68, 10, 2.1)):
        upper = [(x, base + 11 * math.sin(x / 46 + phase) + 4 * math.sin(x / 17)) for x in range(0, W + 6, 6)]
        aurora.poly(upper + [(x, y + height * (.55 + .45 * math.sin(x / 29 + phase))) for x, y in reversed(upper)])
    aurora.paint(img, GREEN)
    snow = Shape()
    snow.poly([(0, 118), (38, 96), (58, 104), (86, 86), (132, 126), (200, 130), (248, 94), (268, 102), (292, 90),
               (318, 108), (318, 150), (0, 150)])
    snow.paint(img, WHITE)
    church = Shape()
    for i, h in enumerate((24, 34, 44, 55, 68, 80)):
        for x in (116 + i * 6.5, 198 - i * 6.5 - 5):
            church.rect(x, 144 - h, x + 5.4, 146)
    church.rect(150, 48, 168, 146)
    church.poly([(150, 48), (159, 24), (168, 48)])
    church.line([(159, 18), (159, 28)], 1.6)
    church.paint(img, BLACK)
    glow = Shape()
    glow.arch(154, 122, 164, 140, v=255)
    for y in (58, 70):
        glow.rect(157.5, y, 160.5, y + 7)
    glow.paint(img, YELLOW)
    town, roofs, lit, r = Shape(), Shape(), Shape(), random.Random(21)
    for x in range(-4, W, 27):
        y, w = r.randint(144, 152), r.randint(19, 24)
        town.rect(x, y, x + w, H)
        roofs.poly([(x - 2, y), (x + w / 2, y - 11), (x + w + 2, y)])
        for wx in (x + 4, x + w - 8):
            lit.rect(wx, y + 4, wx + 4, y + 9)
    town.rect(0, 160, W, H)
    town.paint(img, BLACK)
    roofs.paint(img, RED)
    lit.paint(img, YELLOW)
    return img


def _rome():
    img = _sky(RED, YELLOW, 34, 94)
    _disc(img, 108, 92, 42, WHITE)
    far = Shape()
    _ridge(far, 126, 5, 8)
    far.paint(img, RED)
    wall = Shape()
    wall.poly([(128, 150), (128, 66), (136, 62), (222, 62), (226, 70), (236, 70), (238, 82), (252, 82), (256, 98),
               (274, 100), (278, 150)])
    for y, h in ((74, 15), (99, 17), (126, 19)):
        for x in range(135, 270, 16):
            if y < 90 and x > 212 or y < 110 and x > 244:
                continue
            wall.arch(x, y, x + 9, y + h)
    for x in range(138, 218, 16):
        wall.rect(x, 66, x + 4, 70, v=0)
    wall.paint(img, BLACK)
    near = Shape()
    near.rect(0, 148, W, H)
    for x, top, k in ((54, 66, 1.0), (96, 98, .62), (298, 88, .7)):
        near.line([(x + 3, 150), (x, top + 14 * k)], 5 * k)
        near.line([(x, top + 30 * k), (x - 16 * k, top + 8 * k)], 3 * k)
        near.line([(x, top + 30 * k), (x + 18 * k, top + 8 * k)], 3 * k)
        near.poly([(x - 36 * k, top + 10 * k), (x - 30 * k, top), (x - 12 * k, top - 8 * k), (x + 14 * k, top - 8 * k),
                   (x + 32 * k, top), (x + 38 * k, top + 10 * k), (x + 16 * k, top + 13 * k), (x, top + 10 * k),
                   (x - 18 * k, top + 13 * k)], curve=True)
    near.paint(img, BLACK)
    return img


def _venice():
    img = _sky(RED, YELLOW, 30, 96)
    _disc(img, 238, 90, 36, WHITE)
    city = Shape()
    city.rect(8, 112, 156, 126)
    city.rect(34, 90, 112, 120)
    city.ell(48, 56, 100, 108)
    city.rect(72, 46, 76, 60)
    city.disc(74, 45, 3.5)
    for x, r in ((34, 11), (112, 9)):
        city.ell(x - r, 80, x + r, 80 + 2 * r)
        city.rect(x - 1, 72, x + 1, 84)
    city.rect(136, 46, 150, 120)                       # the bell tower
    city.poly([(134, 46), (143, 16), (152, 46)])
    for y in (52,):
        for x in (138.5, 144.5):
            city.arch(x, y, x + 3, y + 10)
    for x, top, w in ((166, 110, 26), (192, 102, 20), (258, 104, 24), (282, 112, 36)):
        city.rect(x, top, x + w, 126)
        city.poly([(x, top), (x + w / 2, top - 7), (x + w, top)])
    city.paint(img, RED)
    _water(img, 124, BLUE)
    _ripples(img, YELLOW, 128, 238, 34, 4)
    _ripples(img, RED, 128, 76, 44, 6)
    boat = Shape()
    boat.poly([(96, 130), (102, 142), (118, 150), (160, 154), (214, 151), (244, 140), (256, 122), (261, 122),
               (252, 146), (230, 158), (180, 163), (130, 160), (106, 150)], curve=False)
    boat.line([(98, 132), (93, 124)], 2.5)
    for y in (125, 130, 135):
        boat.line([(256, y), (264, y)], 1.8)
    boat.disc(222, 96, 5)
    boat.ell(212, 89, 232, 94)
    boat.rect(218, 86, 226, 91)
    boat.poly([(217, 101), (228, 102), (229, 122), (232, 150), (226, 150), (222, 128), (218, 150), (212, 150),
               (216, 122)])
    boat.line([(220, 107), (206, 118)], 3)
    boat.line([(212, 100), (188, 168)], 2)
    for x in (30, 46):
        boat.line([(x, 170), (x + 2, 116 if x == 30 else 130)], 4)
        boat.disc(x + 2, 116 if x == 30 else 130, 3.5)
    boat.paint(img, BLACK)
    return img


CITIES = {"NBO": _nairobi, "GIG": _rio, "CDG": _paris, "HND": _tokyo, "CAI": _cairo, "SFO": _san_francisco,
          "SYD": _sydney, "KEF": _reykjavik, "FCO": _rome, "VCE": _venice}


def draw(code: str) -> Image.Image:
    """The W x H picture for a city in CITIES."""
    return CITIES[code]()
