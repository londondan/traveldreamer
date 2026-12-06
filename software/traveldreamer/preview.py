"""Approximate how a rendered screen looks on the real Spectra 6 panel (laptop preview only).

Our PNGs use pure colours (red 200,30,30 and so on). The panel shows duller ones: white is light
grey and red is brick. PANEL_LOOK holds Pimoroni's own estimates of the panel's colours, taken from
the `inky` driver for this panel (its SATURATED_PALETTE, 2026-12-06). They are estimates, not
measurements of this particular panel, so use the preview to compare designs, not to match colours.

    python -m traveldreamer.preview out/latest.png            # writes out/latest_panel.png (side by side)
    python -m traveldreamer.preview in.png out.png --only     # the simulated picture alone
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from .palette import PAL

PANEL_LOOK = {
    PAL["black"]: (0, 0, 0),
    PAL["white"]: (161, 164, 165),
    PAL["yellow"]: (208, 190, 71),
    PAL["red"]: (156, 72, 75),
    PAL["blue"]: (61, 59, 94),
    PAL["green"]: (58, 91, 70),
}


def simulate(img: Image.Image, look: dict | None = None) -> Image.Image:
    """Replace each of the six pure colours with how the panel shows it. Other colours are left as they are."""
    look = look or PANEL_LOOK
    src = img.convert("RGB")
    out = src.copy()
    px, dst = src.load(), out.load()
    w, h = src.size
    for x in range(w):
        for y in range(h):
            c = px[x, y]
            if c in look:
                dst[x, y] = look[c]
    return out


def side_by_side(img: Image.Image, gap: int = 12) -> Image.Image:
    """The pure-colour render above its simulated panel look, on a neutral background."""
    sim = simulate(img)
    sheet = Image.new("RGB", (img.width, img.height * 2 + gap), (90, 90, 90))
    sheet.paste(img.convert("RGB"), (0, 0))
    sheet.paste(sim, (0, img.height + gap))
    return sheet


def contact_sheet(items: list, cols: int = 2, pad: int = 16, label_h: int = 26) -> Image.Image:
    """items: [(label, image)] -> a grid with labels, for comparing designs."""
    w, h = items[0][1].size
    rows = -(-len(items) // cols)
    sheet = Image.new("RGB", (cols * w + (cols + 1) * pad, rows * (h + label_h) + (rows + 1) * pad), (60, 60, 60))
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(items):
        x, y = pad + (i % cols) * (w + pad), pad + (i // cols) * (h + label_h + pad)
        d.text((x, y + 6), label, fill=(255, 255, 255))
        sheet.paste(im.convert("RGB"), (x, y + label_h))
    return sheet


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("src", type=Path)
    ap.add_argument("dest", type=Path, nargs="?")
    ap.add_argument("--only", action="store_true", help="write just the simulated picture")
    a = ap.parse_args()
    img = Image.open(a.src)
    dest = a.dest or a.src.with_name(a.src.stem + "_panel.png")
    (simulate(img) if a.only else side_by_side(img)).save(dest)
    print("wrote", dest)


if __name__ == "__main__":
    main()
