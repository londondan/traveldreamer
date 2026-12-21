"""Font sizes whose strokes come out even on the panel (laptop tool; the Pi only reads the result).

Text is drawn with no anti-aliasing (R5), so every stroke is a whole number of pixels. At some sizes the font's
hinting rounds the capitals to one width and the lowercase to another: an H with 2 px stems beside an h with
1 px stems, or a T bar thicker than the arms of an E. At other sizes every vertical stem is the same width, and
every horizontal bar is too. This measures each size of each bundled font and keeps the even ones in
assets/fonts/even_sizes.json; fonts.py then only uses those.

    python -m traveldreamer.fontsizes             # re-measure and rewrite the file
    python -m traveldreamer.fontsizes --show      # print the table for each role
"""
from __future__ import annotations

import argparse
import collections
import json

from PIL import Image, ImageDraw

from . import fonts

SIZES = range(9, 101)
LETTERS = "HIEFLTUilhnmukbdpq"               # each has one straight vertical stem
DIGITS = "14"                                # prices and times; a thin 1 beside a thick H looks wrong
STEM_GLYPHS = LETTERS + DIGITS
BAND = {**dict.fromkeys("bdhkl", "top"), **dict.fromkeys("pq", "bottom")}    # where only the stem is drawn
PATH = fonts.FONT_DIR / "even_sizes.json"


def _render(role: str, size: int, ch: str) -> Image.Image:
    im = Image.new("1", (size * 2, size * 2), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((size // 2, size), ch, font=fonts.get(role, size), fill=1, anchor="ls")
    return im


def _runs(values) -> list[int]:
    out, n = [], 0
    for v in values:
        if v:
            n += 1
        elif n:
            out.append(n)
            n = 0
    if n:
        out.append(n)
    return out


def stem_width(role: str, size: int, ch: str) -> int | None:
    """Width of the glyph's vertical stem: the commonest run in the lower part, below any arch or bowl."""
    im = _render(role, size, ch)
    bb = im.getbbox()
    if not bb:
        return None
    x0, y0, x1, y1 = bb
    px = im.load()
    seen = collections.Counter()
    h = y1 - y0
    where = BAND.get(ch)
    rows = (range(y0 + 1, y0 + max(2, h // 4)) if where == "top" else
            range(y1 - max(2, h // 4), y1 - 1) if where == "bottom" else
            range(y0 + int(h * .55), y1 - 1))               # below any arch or bowl
    for y in rows:
        for r in _runs(px[x, y] for x in range(x0, x1)):
            seen[r] += 1
    narrow = [w for w, _ in seen.most_common() if w <= max(2, size // 4)]
    return narrow[0] if narrow else None


def bar_thicknesses(role: str, size: int) -> set[int]:
    """Thickness of the T bar, the E's top and bottom arms, the F's top arm and the L's foot."""
    out = set()
    for ch, where, pick in (("T", .2, 0), ("E", .8, 0), ("E", .8, -1), ("F", .8, 0), ("L", .8, -1)):
        im = _render(role, size, ch)
        bb = im.getbbox()
        if not bb:
            continue
        x0, y0, x1, y1 = bb
        x = x0 + int((x1 - x0) * where)
        r = _runs(im.getpixel((x, y)) for y in range(y0, y1))
        if r:
            out.add(r[pick])
    return out


def measure(role: str, size: int) -> dict:
    stems = {ch: stem_width(role, size, ch) for ch in STEM_GLYPHS}
    letters = {stems[c] for c in LETTERS if stems[c]}
    digits = {stems[c] for c in DIGITS if stems[c]}
    return {"letters": sorted(letters), "digits": sorted(digits), "bars": sorted(bar_thicknesses(role, size))}


def build() -> dict:
    """role -> {"letters": sizes where every letter's stem matches, "all": the same with the digits too}."""
    out = {}
    for role in fonts.CANDIDATES:
        out[role] = {"letters": [], "all": []}
        for size in SIZES:
            m = measure(role, size)
            if len(m["letters"]) == 1:
                out[role]["letters"].append(size)
                if m["digits"] == m["letters"]:
                    out[role]["all"].append(size)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--show", action="store_true", help="print each size's stems and bars instead of writing")
    a = ap.parse_args()
    if not fonts.bundled():
        raise SystemExit("the bundled fonts are missing: the table is only valid for them")
    if a.show:
        for role in fonts.CANDIDATES:
            for s in SIZES:
                m = measure(role, s)
                print(f"{role:8}{s:4}  letters {m['letters']}  digits {m['digits']}  bars {m['bars']}")
        return
    table = build()
    PATH.write_text(json.dumps(table) + "\n")
    for role, kinds in table.items():
        for kind, sizes in kinds.items():
            print(f"{role:8}{kind:8}{sizes}")
    print("wrote", PATH)


if __name__ == "__main__":
    main()
