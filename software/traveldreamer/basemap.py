"""World map base layer, pre-rendered once on the laptop (shapefile -> assets/basemap.png).

The Pi only loads the PNG. Rebuild with:  python -m traveldreamer.basemap   (needs pyshp)
"""
from __future__ import annotations

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .config import ROOT
from .palette import PAL

MAPW, MAPH = 480, 250
LAT0, LAT1 = 78, -56          # Antarctica dropped
PATH = ROOT / "assets" / "basemap.png"            # the "borders" style (the V0 look)
# name -> (land colour, file, shore fade). "coast" is yellow land with a thick black coastline;
# "soft" and "softer" have no outline: the land edge dissolves into the sea in a pixel-by-pixel pattern.
STYLES = {"borders": (PAL["white"], PATH, 0),
          "coast": (PAL["yellow"], ROOT / "assets" / "basemap_coast.png", 0),
          "soft": (PAL["yellow"], ROOT / "assets" / "basemap_soft.png", 1),
          "softer": (PAL["yellow"], ROOT / "assets" / "basemap_softer.png", 2),
          "bold": (PAL["green"], ROOT / "assets" / "basemap_bold.png", 0)}
SHAPES = ROOT / "assets" / "naturalearth" / "naturalearth_lowres"


def proj(lat: float, lon: float, w: int = MAPW, h: int = MAPH) -> tuple:
    return (lon + 180) / 360 * w, (LAT0 - lat) / (LAT0 - LAT1) * h


def build(land: tuple = PAL["white"], edge: int = 1, fade: int = 0) -> Image.Image:
    """White sea and flat land. Defaults give the V0 look: white land, 1 px black country borders.

    fade=1 or 2 draws no outline at all. Land is flat colour and the sea next to it gets a checkerboard fringe
    of the land colour (fade=2 adds a sparser second fringe), which the eye blends into a soft shore. The
    pattern uses only the land colour and white, so there are no new colours.
    """
    rings = _rings()
    if fade:
        return _faded(rings, land, fade)
    img = Image.new("RGB", (MAPW, MAPH), PAL["white"])
    d = ImageDraw.Draw(img)
    for pts in rings:
        d.polygon(pts, fill=land, outline=PAL["black"])
        if edge > 1:
            d.line(pts + [pts[0]], fill=PAL["black"], width=edge, joint="curve")
    return img


def _rings(scale: int = 1) -> list:
    """Every outline in the shapefile, in map pixels times `scale`."""
    import shapefile  # pyshp, laptop only

    rings = []
    for s in shapefile.Reader(str(SHAPES)).shapes():
        parts = list(s.parts) + [len(s.points)]
        for i in range(len(s.parts)):
            pts = [proj(la, lo, MAPW * scale, MAPH * scale) for lo, la in s.points[parts[i]:parts[i + 1]]]
            if len(pts) > 2:
                rings.append(pts)
    return rings


COAST_PX = 3                           # width of the "coast" style's black coastline


def _coast() -> Image.Image:
    """White sea, yellow land and a COAST_PX black coastline just outside the land. Drawn at 4x with the small
    jags rounded off, then cut back to one bit, so the edge looks much less stepped."""
    import math

    ss = 4
    m = Image.new("L", (MAPW * ss, MAPH * ss), 0)
    md = ImageDraw.Draw(m)
    for pts in _rings(ss):
        md.polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2 * ss)).point(lambda v: 255 if v >= 118 else 0)
    grown, r = m, COAST_PX * ss
    for a in range(24):                # a round brush: the land shifted every way by the line width
        angle = a / 24 * 2 * math.pi
        shifted = Image.new("L", m.size, 0)
        shifted.paste(m, (round(r * math.cos(angle)), round(r * math.sin(angle))))
        grown = ImageChops.lighter(grown, shifted)

    def cut(mask):
        return mask.resize((MAPW, MAPH), Image.BOX).point(lambda v: 255 if v >= 128 else 0)

    img = Image.new("RGB", (MAPW, MAPH), PAL["white"])
    img.paste(PAL["black"], (0, 0), cut(grown))
    img.paste(PAL["yellow"], (0, 0), cut(m))
    return img


def _faded(rings: list, land: tuple, fade: int) -> Image.Image:
    mask = Image.new("L", (MAPW, MAPH), 0)
    md = ImageDraw.Draw(mask)
    for pts in rings:
        md.polygon(pts, fill=255)
    mask = mask.point(lambda v: 255 if v > 127 else 0)
    ring1 = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask)
    dots = [(ring1, lambda x, y: (x + y) % 2 == 0)]
    if fade >= 2:
        ring2 = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(5)), mask.filter(ImageFilter.MaxFilter(3)))
        dots.append((ring2, lambda x, y: x % 2 == 0 and y % 2 == 0))
    img = Image.new("RGB", (MAPW, MAPH), PAL["white"])
    img.paste(land, (0, 0), mask)
    for ring, keep in dots:
        pattern = Image.new("L", (MAPW, MAPH), 0)
        pattern.putdata([255 if keep(x, y) else 0 for y in range(MAPH) for x in range(MAPW)])
        img.paste(land, (0, 0), ImageChops.multiply(ring, pattern))
    return img


# Rough deserts (lon, lat, half-width, half-height in degrees) and polar caps for the "bold" style.
DESERTS = [(10, 23, 28, 8), (45, 24, 11, 8), (58, 33, 8, 5), (96, 42, 14, 5), (71, 27, 4, 3), (134, -25, 14, 9),
           (20, -23, 8, 6), (-112, 34, 7, 6), (-105, 28, 5, 4), (-69, -24, 2.5, 6), (-68, -44, 4, 5), (45, 7, 4, 4)]
SS = 3


def _noise(size: tuple, wobble: float) -> Image.Image:
    """Smooth grey noise around 128, the same on every machine (Pillow's effect_noise uses the C library's rand(),
    which differs between the laptop and the Pi, so the shipped map would not match a build there)."""
    import random

    rnd = random.Random(11)
    small = Image.new("L", (size[0] // 12, size[1] // 12))
    small.putdata([max(0, min(255, int(128 + rnd.gauss(0, 90 * wobble)))) for _ in range(small.width * small.height)])
    return small.resize(size, Image.BILINEAR)


def _bold() -> Image.Image:
    """Blue sea, green land with yellow deserts and white ice, a 2 px black coastline and, outside it,
    a 2 px white band along every shore. Drawn at 3x and reduced, so the edges sit where the coverage puts them."""
    import math

    import shapefile  # pyshp, laptop only

    big = (MAPW * SS, MAPH * SS)

    def sp(lat, lon):
        x, y = proj(lat, lon, MAPW * SS, MAPH * SS)
        return x, y

    def mask(polys, blur=0):
        m = Image.new("L", big, 0)
        md = ImageDraw.Draw(m)
        for pts in polys:
            md.polygon(pts, fill=255)
        return m.filter(ImageFilter.GaussianBlur(blur * SS)) if blur else m

    def crisp(m):
        return m.resize((MAPW, MAPH), Image.BOX).point(lambda v: 255 if v >= 128 else 0)

    def grow(m, px):
        return m.filter(ImageFilter.GaussianBlur(px / 1.6)).point(lambda v: 255 if v >= 45 else 0)

    rings = []
    for s in shapefile.Reader(str(SHAPES)).shapes():
        parts = list(s.parts) + [len(s.points)]
        for i in range(len(s.parts)):
            pts = [sp(la, lo) for lo, la in s.points[parts[i]:parts[i + 1]]]
            if len(pts) > 2:
                rings.append(pts)
    land = crisp(mask(rings))

    def blob(m, wobble, blur):                 # a soft shape cut at 50% after a little smooth noise: an organic edge
        noise = _noise(big, wobble).filter(ImageFilter.GaussianBlur(5 * SS))
        soft = m.filter(ImageFilter.GaussianBlur(blur * SS))
        return crisp(ImageChops.add(soft, noise, 1, -128))

    def ellipse(lo, la, rx, ry):
        return [sp(la + ry * math.sin(t / 18 * math.pi), lo + rx * math.cos(t / 18 * math.pi)) for t in range(36)]

    def band(lat0, lat1):
        return [sp(lat0, lo) for lo in range(-180, 181, 6)] + [sp(lat1, lo) for lo in range(180, -181, -6)]

    deserts = blob(mask([ellipse(*d) for d in DESERTS]), 1.0, 5)
    ice = blob(mask([band(66, 90), band(-62, -90),
                     [sp(72 + 11 * math.sin(t / 12 * math.pi), -42 + 22 * math.cos(t / 12 * math.pi)) for t in range(24)]]), .6, 2)
    img = Image.new("RGB", (MAPW, MAPH), PAL["blue"])
    near, far = grow(land, 2), grow(land, 4)
    img.paste(PAL["white"], (0, 0), ImageChops.subtract(far, land))
    img.paste(PAL["green"], (0, 0), land)
    img.paste(PAL["yellow"], (0, 0), ImageChops.multiply(deserts, land))
    img.paste(PAL["white"], (0, 0), ImageChops.multiply(ice, land))
    img.paste(PAL["black"], (0, 0), ImageChops.subtract(near, land))
    return img


def build_style(style: str) -> Image.Image:
    if style == "bold":
        return _bold()
    if style == "coast":
        return _coast()
    land, _, fade = STYLES[style]
    return build(land, 1, fade)


def get(style: str = "borders") -> Image.Image:
    """The pre-rendered map for a style (built and saved on first use if the PNG is missing)."""
    path = STYLES[style][1]
    if path.exists():
        im = Image.open(path).convert("RGB")
        if im.size == (MAPW, MAPH):
            return im
    im = build_style(style)
    im.save(path)
    return im


if __name__ == "__main__":
    for name, (_, path, _) in STYLES.items():
        build_style(name).save(path)
        print("wrote", path)
