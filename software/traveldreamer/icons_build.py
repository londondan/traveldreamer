"""Rebuild the tag icons (assets/icons/<tag>.png) from the Tabler SVG sources in assets/icons/svg/.

    python -m traveldreamer.icons_build [--size 28] [--stroke 2]

Laptop only, and macOS only: the SVGs are drawn by the system's QuickLook renderer (`qlmanage`), so nothing
extra needs installing. Each icon is drawn large, shrunk to `size` px, and a pixel becomes black where the
drawing covers at least half of it, so every icon is pure black on transparent with no grey edge pixels
(the panel has no greys). The stroke is kept at `stroke` whole pixels whatever the size, which is why
28 px icons keep detail (a fish's eye, a flower's petals) that 24 px icons lose.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from .config import ROOT

ICON_DIR = ROOT / "assets" / "icons"
SVG_DIR = ICON_DIR / "svg"
DRAW = 480                                   # px the SVG is drawn at before shrinking

# tag -> Tabler icon name (outline style); the same table is in assets/icons/README.md
TABLER = {
    "art": "palette", "beach": "beach", "bike": "bike", "boat": "sailboat", "bridge": "building-bridge-2",
    "castle": "building-castle", "church": "building-church", "city": "buildings", "coffee": "coffee",
    "desert": "cactus", "festival": "confetti", "fish": "fish", "food": "tools-kitchen-2", "garden": "flower",
    "hike": "trekking", "lights": "sparkles", "market": "building-store", "monument": "building-monument",
    "mosque": "building-mosque", "mountain": "mountain", "music": "music", "nature": "trees",
    "pyramid": "pyramid", "shopping": "shopping-bag", "snow": "snowflake", "spa": "bath", "swim": "swimming",
    "temple": "building-pavilion", "train": "train", "volcano": "volcano", "wildlife": "paw", "wine": "glass-full",
}


def prepare_svg(text: str, stroke_px: float, size: int) -> str:
    """The SVG with its comment removed, black strokes, drawn at DRAW px, with a stroke of `stroke_px` at `size` px."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S).replace("currentColor", "#000000")
    text = re.sub(r'\bwidth="24"', f'width="{DRAW}"', text, count=1)
    text = re.sub(r'\bheight="24"', f'height="{DRAW}"', text, count=1)
    return re.sub(r'stroke-width="[^"]*"', f'stroke-width="{stroke_px * 24 / size:.4f}"', text, count=1)


def to_icon(drawn: Image.Image, size: int) -> Image.Image:
    """Shrink a black-on-white drawing to `size` px: black where at least half covered, else transparent."""
    grey = drawn.convert("L").resize((size, size), Image.BOX)
    alpha = grey.point(lambda v: 255 if v < 128 else 0)
    icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    icon.putalpha(alpha)
    return icon


def build(size: int = 28, stroke: float = 2, tags=None) -> list:
    tags = list(tags or TABLER)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        files = []
        for tag in tags:
            src = SVG_DIR / f"{TABLER[tag]}.svg"
            (tmp / f"{tag}.svg").write_text(prepare_svg(src.read_text(encoding="utf-8"), stroke, size))
            files.append(str(tmp / f"{tag}.svg"))
        out = tmp / "out"
        out.mkdir()
        subprocess.run(["qlmanage", "-t", "-s", str(DRAW), "-o", str(out)] + files, check=True,
                       capture_output=True)
        for tag in tags:
            to_icon(Image.open(out / f"{tag}.svg.png"), size).save(ICON_DIR / f"{tag}.png")
    return tags


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--size", type=int, default=28)
    ap.add_argument("--stroke", type=float, default=2)
    a = ap.parse_args()
    print(f"built {len(build(a.size, a.stroke))} icons at {a.size} px, {a.stroke:g} px strokes")


if __name__ == "__main__":
    main()
