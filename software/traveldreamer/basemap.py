"""World map base layer, pre-rendered once on the laptop (shapefile -> assets/basemap.png).

The Pi only loads the PNG. Rebuild with:  python -m traveldreamer.basemap   (needs pyshp)
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from .config import ROOT
from .palette import PAL

MAPW, MAPH = 480, 250
LAT0, LAT1 = 78, -56          # Antarctica dropped
PATH = ROOT / "assets" / "basemap.png"            # the "borders" style (the V0 look)
# name -> (land colour, draw country borders, file). "coast" is yellow land with coastlines only.
STYLES = {"borders": (PAL["white"], True, PATH),
          "coast": (PAL["yellow"], False, ROOT / "assets" / "basemap_coast.png")}
SHAPES = ROOT / "assets" / "naturalearth" / "naturalearth_lowres"


def proj(lat: float, lon: float, w: int = MAPW, h: int = MAPH) -> tuple:
    return (lon + 180) / 360 * w, (LAT0 - lat) / (LAT0 - LAT1) * h


def build(land: tuple = PAL["white"], edge: int = 1, borders: bool = True) -> Image.Image:
    """The base map. Defaults give the shipped look: white land, 1 px black country borders.

    borders=False draws coastlines only: every country is first drawn black with a thick edge, then all
    the countries are filled with the land colour on top, so only the outer edge of each landmass stays black.
    """
    import shapefile  # pyshp, laptop only

    img = Image.new("RGB", (MAPW, MAPH), PAL["white"])
    d = ImageDraw.Draw(img)
    rings = []
    for s in shapefile.Reader(str(SHAPES)).shapes():
        parts = list(s.parts) + [len(s.points)]
        for i in range(len(s.parts)):
            pts = [proj(la, lo) for lo, la in s.points[parts[i]:parts[i + 1]]]
            if len(pts) > 2:
                rings.append(pts)
    if borders:
        for pts in rings:
            d.polygon(pts, fill=land, outline=PAL["black"])
            if edge > 1:
                d.line(pts + [pts[0]], fill=PAL["black"], width=edge, joint="curve")
    else:
        for pts in rings:
            d.polygon(pts, fill=PAL["black"])
            d.line(pts + [pts[0]], fill=PAL["black"], width=edge + 1, joint="curve")
        for pts in rings:
            d.polygon(pts, fill=land)
    return img


def build_style(style: str) -> Image.Image:
    land, borders, _ = STYLES[style]
    return build(land, 1, borders)


def get(style: str = "borders") -> Image.Image:
    """The pre-rendered map for a style (built and saved on first use if the PNG is missing)."""
    path = STYLES[style][2]
    if path.exists():
        im = Image.open(path).convert("RGB")
        if im.size == (MAPW, MAPH):
            return im
    im = build_style(style)
    im.save(path)
    return im


if __name__ == "__main__":
    for name, (_, _, path) in STYLES.items():
        build_style(name).save(path)
        print("wrote", path)
