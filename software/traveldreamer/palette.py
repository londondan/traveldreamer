"""The six panel colours (same values as prototypes/render_mock.py)."""
from __future__ import annotations

from PIL import Image

PAL = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "red": (200, 30, 30),
    "yellow": (240, 220, 40),
    "green": (40, 140, 70),
    "blue": (40, 70, 170),
}
PALETTE = list(PAL.values())


def _palette_image() -> Image.Image:
    flat = [c for rgb in PALETTE for c in rgb]
    p = Image.new("P", (1, 1))
    p.putpalette(flat + [0] * (768 - len(flat)))
    return p


def quantize(img: Image.Image) -> Image.Image:
    """Nearest-colour mapping to the six panel colours, no dithering (R5). Runs in C: the Zero is slow."""
    q = img.convert("RGB").quantize(palette=_palette_image(), dither=0)
    return q.convert("RGB")


def colours_used(img: Image.Image) -> set:
    return {c for _, c in img.convert("RGB").getcolors(maxcolors=1 << 24)}
