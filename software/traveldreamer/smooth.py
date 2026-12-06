"""Even-looking lines and circles on a panel that only has six flat colours.

Drawing a curve straight onto an 800x480 picture leaves bumps: a 3 px stroke is thicker in some places
than others, and small circles come out lopsided. Here a pixel is switched on exactly when its centre lies
inside the shape: within half the stroke width of the line, or within the radius of the circle. That gives
even thickness along the whole curve, round ends and joints, and circles that are perfectly symmetric.
Every pixel is still exactly one flat colour, so no new colours appear (unlike anti-aliasing, which needs
greys the panel does not have).

Only pixels near the shape are visited, so an arc of 40 segments costs a few thousand checks.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw


def _seg_dist2(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    """Squared distance from point (px, py) to the segment a-b."""
    dx, dy = bx - ax, by - ay
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / n))
    qx, qy = ax + t * dx - px, ay + t * dy - py
    return qx * qx + qy * qy


def _paste(img: Image.Image, on: set, colour: tuple) -> None:
    if not on:
        return
    xs, ys = [p[0] for p in on], [p[1] for p in on]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs) + 1, max(ys) + 1
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).point([(x - x0, y - y0) for x, y in on], fill=255)
    img.paste(colour, (x0, y0, x1, y1), mask)


def stroke(img: Image.Image, pts: list, width: float, colour: tuple) -> None:
    """A polyline of even thickness `width` px with round joints and ends."""
    r = width / 2
    r2 = r * r
    on = set()
    for (ax, ay), (bx, by) in zip(pts, pts[1:] if len(pts) > 1 else pts):
        for x in range(max(0, math.floor(min(ax, bx) - r)), min(img.width, math.ceil(max(ax, bx) + r) + 1)):
            for y in range(max(0, math.floor(min(ay, by) - r)), min(img.height, math.ceil(max(ay, by) + r) + 1)):
                if (x, y) not in on and _seg_dist2(x + 0.5, y + 0.5, ax, ay, bx, by) <= r2:
                    on.add((x, y))
    _paste(img, on, colour)


def disk(img: Image.Image, cx: float, cy: float, r: float, colour: tuple) -> None:
    """A filled circle of radius `r` px centred on (cx, cy)."""
    r2 = r * r
    on = {(x, y)
          for x in range(max(0, math.floor(cx - r)), min(img.width, math.ceil(cx + r) + 1))
          for y in range(max(0, math.floor(cy - r)), min(img.height, math.ceil(cy + r) + 1))
          if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r2}
    _paste(img, on, colour)
