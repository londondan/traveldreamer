"""World map base layer, pre-rendered once on the laptop (shapefile -> assets/basemap.png).

The Pi only loads the PNG. Rebuild with:  python -m traveldreamer.basemap   (needs pyshp)
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from .config import ROOT
from .palette import PAL

MAPW, MAPH = 480, 250
LAT0, LAT1 = 78, -56          # Antarctica dropped
PATH = ROOT / "assets" / "basemap.png"
SHAPES = ROOT / "assets" / "naturalearth" / "naturalearth_lowres"


def proj(lat: float, lon: float, w: int = MAPW, h: int = MAPH) -> tuple:
    return (lon + 180) / 360 * w, (LAT0 - lat) / (LAT0 - LAT1) * h


def build() -> Image.Image:
    import shapefile  # pyshp, laptop only

    img = Image.new("RGB", (MAPW, MAPH), PAL["white"])
    d = ImageDraw.Draw(img)
    for s in shapefile.Reader(str(SHAPES)).shapes():
        parts = list(s.parts) + [len(s.points)]
        for i in range(len(s.parts)):
            pts = [proj(la, lo) for lo, la in s.points[parts[i]:parts[i + 1]]]
            if len(pts) > 2:
                d.polygon(pts, fill=PAL["white"], outline=PAL["black"])
    return img


def get() -> Image.Image:
    if PATH.exists():
        im = Image.open(PATH).convert("RGB")
        if im.size == (MAPW, MAPH):
            return im
    im = build()
    im.save(PATH)
    return im


if __name__ == "__main__":
    build().save(PATH)
    print("wrote", PATH)
