"""Screen renderer (requirements section 6). 800x480: map pane 480 wide, poster pane 320.

Text is drawn without anti-aliasing and every fill is a panel colour (R5), so the final
nearest-colour mapping is a safety net rather than a fix-up.
"""
from __future__ import annotations

from datetime import date

from PIL import Image, ImageDraw

from . import basemap, fonts, icons
from .palette import PAL, quantize
from .qr import flights_url, qr_image

W, H, MAPW, MAPH = 800, 480, basemap.MAPW, basemap.MAPH
PX0 = MAPW + 2                         # poster pane starts after the 2 px divider
SLOT_COLOURS = [PAL["red"], PAL["blue"], PAL["green"]]
DEFAULT_ORIGIN = (35.2140, -80.9431)   # CLT
BLACK, WHITE, YELLOW = PAL["black"], PAL["white"], PAL["yellow"]


def fmt_dur(mins) -> str:
    return f"{mins // 60}h {mins % 60:02d}m" if mins else ""


def fmt_stops(n) -> str:
    if n is None:
        return ""
    return "Nonstop" if n == 0 else f"{n} stop" + ("s" if n != 1 else "")


def window_label(window) -> str:
    if not window:
        return ""
    s, e = window.start, window.end
    span = f"{s:%b} {s.day}–{e.day}" if s.month == e.month else f"{s:%b} {s.day} – {e:%b} {e.day}"
    return f"Priced for {window.name}, {span}"


def _draw(im: Image.Image) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    return d


def _text(d, xy, text, role, size, fill, anchor="la", maxw=None, min_size=None):
    f, text = fonts.fit(role, text, size, maxw, min_size) if maxw else (fonts.get(role, size), text)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def _draw_map(img, trio, active, origin):
    img.paste(basemap.get(), (0, 0))
    d = _draw(img)
    clt = basemap.proj(*origin)
    for i, t in enumerate(trio):
        p = basemap.proj(*t.pos)
        mx, my = (clt[0] + p[0]) / 2, min(clt[1], p[1]) - abs(p[0] - clt[0]) * 0.25
        pts = [((1 - u) ** 2 * clt[0] + 2 * (1 - u) * u * mx + u * u * p[0],
                (1 - u) ** 2 * clt[1] + 2 * (1 - u) * u * my + u * u * p[1])
               for u in (k / 40 for k in range(41))]
        d.line(pts, fill=SLOT_COLOURS[i], width=3 if i == active else 2)
    for i, t in enumerate(trio):                       # dots on top of every arc
        p = basemap.proj(*t.pos)
        r = 9 if i == active else 7
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=SLOT_COLOURS[i], outline=BLACK, width=2)
        _text(d, p, str(i + 1), "bold", 12, WHITE, "mm")
    d.rectangle([clt[0] - 5, clt[1] - 5, clt[0] + 5, clt[1] + 5], fill=BLACK, outline=WHITE)


def _draw_list(d, trio, active):
    rh = (H - MAPH) // 3
    for i, t in enumerate(trio):
        y = MAPH + i * rh
        on = i == active
        fg = WHITE if on else BLACK
        if on:
            d.rectangle([0, y, MAPW - 1, y + rh - 1], fill=BLACK)
        d.line([0, y, MAPW, y], fill=BLACK)
        cy = y + rh // 2
        d.ellipse([12, cy - 12, 36, cy + 12], fill=SLOT_COLOURS[i], outline=WHITE if on else BLACK, width=2)
        _text(d, (24, cy), str(i + 1), "bold", 16, WHITE, "mm")
        _text(d, (50, y + 36), t.name, "display", 40, fg, "ls", maxw=265)
        sub = f"{t.country} · {fmt_dur(t.duration_min)}" if t.duration_min else t.country
        _text(d, (50, y + 63), sub, "body", 16, fg, "ls", maxw=265, min_size=14)
        _text(d, (MAPW - 12, cy), f"${t.price:,}", "display", 52, fg, "rm", maxw=150)


def _draw_poster(img, d, t, i, window, origin_code, known_for, weather):
    d.rectangle([PX0, 0, W, 120], fill=SLOT_COLOURS[i])
    _text(d, (W - 10, 8), window_label(window), "body", 16, WHITE, "ra", maxw=PW - 20, min_size=12)
    _text(d, (PX0 + 12, 88), t.name, "display", 60, WHITE, "ls", maxw=PW - 24, min_size=40)
    _text(d, (PX0 + 12, 112), t.country, "bold", 18, YELLOW, "ls", maxw=PW - 24, min_size=16)
    _text(d, (PX0 + 12, 195), f"${t.price:,}", "display", 80, BLACK, "ls", maxw=PW - 24, min_size=40)
    _text(d, (PX0 + 14, 218), "per person, round trip", "body", 16, BLACK, "ls")
    if known_for:
        for k, (text, icon) in enumerate(known_for[:3]):
            cy = 242 + k * 28
            ic = icons.load(icon) if icon else None
            if ic:
                img.paste(ic, (PX0 + 12, cy - 12), ic)
            else:
                d.ellipse([PX0 + 20, cy - 4, PX0 + 28, cy + 4], fill=SLOT_COLOURS[i])
            _text(d, (PX0 + 44, cy), text, "body", 18, BLACK, "lm", maxw=KNOWN_W, min_size=16)
    else:                                              # S7: no cached text yet
        _text(d, (PX0 + 14, 250), f"{t.name}, {t.country}", "body", 18, BLACK, "lm", maxw=PW - 28, min_size=16)
        _text(d, (PX0 + 14, 278), f"{fmt_dur(t.duration_min)} flight from {origin_code}", "body", 18, BLACK, "lm",
              maxw=PW - 28, min_size=16)
    d.line([PX0 + 12, 316, W - 12, 316], fill=BLACK)
    if weather:
        _text(d, (PX0 + 14, 330), weather, "bold", 16, BLACK, "lm", maxw=PW - 28, min_size=13)
    # the fallback text above already gives the flight time, so do not repeat it
    flight = " · ".join(x for x in (fmt_dur(t.duration_min) if known_for else "", fmt_stops(t.stops)) if x)
    lines = [x for x in (flight, t.airline, f"{origin_code} to {t.code}") if x]
    for k, line in enumerate(lines):
        _text(d, (PX0 + 14, 370 + k * 26), line, "body", 16, BLACK, "lm", maxw=QR_X - PX0 - 20, min_size=13)
    if window:
        q = qr_image(flights_url(origin_code, t.code, window.start, window.end), 100)
        img.paste(q, (W - q.width - 8, 448 - q.height))


PW = W - PX0
QR_X = W - 8 - 100
KNOWN_W = PW - 52                      # room for one "known for" line beside its icon


def render_screen(slot: int, trio=None, window=None, updated: str = "", stale: bool = False,
                  origin=DEFAULT_ORIGIN, origin_code: str = "CLT", content: dict | None = None,
                  weather: dict | None = None) -> Image.Image:
    """content: airport code -> [(text, icon_tag), ...] (up to 3). weather: airport code -> one line."""
    img = Image.new("RGB", (W, H), WHITE)
    d = _draw(img)
    if trio:
        active = (slot - 1) % len(trio)
        _draw_map(img, trio, active, origin)
        d = _draw(img)
        _draw_list(d, trio, active)
        d.line([MAPW, 0, MAPW, H], fill=BLACK, width=2)
        t = trio[active]
        _draw_poster(img, d, t, active, window, origin_code, (content or {}).get(t.code), (weather or {}).get(t.code))
    else:                                              # R10: same layout, no prices
        img.paste(basemap.get(), (0, 0))
        d = _draw(img)
        clt = basemap.proj(*origin)
        d.rectangle([clt[0] - 5, clt[1] - 5, clt[0] + 5, clt[1] + 5], fill=BLACK, outline=WHITE)
        _text(d, (MAPW // 2, MAPH + (H - MAPH) // 2), "Fetching your first flights", "display", 40, BLACK, "mm",
              maxw=MAPW - 40)
        d.line([MAPW, 0, MAPW, H], fill=BLACK, width=2)
        d.rectangle([PX0, 0, W, 120], fill=PAL["blue"])
        _text(d, (PX0 + 12, 84), "Warming up", "display", 48, WHITE, "ls", maxw=PW - 24, min_size=36)
    d.line([PX0, 452, W, 452], fill=BLACK)
    if stale:
        d.ellipse([PX0 + 10, 460, PX0 + 18, 468], fill=PAL["red"])
    _text(d, (PX0 + (26 if stale else 12), 466), f"Updated {updated}" if updated else "Not updated yet", "body", 16,
          BLACK, "lm")
    return quantize(img)
