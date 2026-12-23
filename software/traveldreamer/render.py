"""Screen renderer (requirements section 6). 800x480: map pane 480 wide, poster pane 320.

Text is drawn without anti-aliasing and every fill is a panel colour (R5), so the final
nearest-colour mapping is a safety net rather than a fix-up.
"""
from __future__ import annotations

import logging
from datetime import date

from PIL import Image, ImageDraw

from . import basemap, fonts, icons, scene, smooth
from .palette import PAL, quantize
from .qr import flights_url, qr_image

log = logging.getLogger(__name__)
W, H, MAPW, MAPH = 800, 480, basemap.MAPW, basemap.MAPH
PX0 = MAPW + 2                         # poster pane starts after the 2 px divider
SLOT_COLOURS = [PAL["red"], PAL["blue"], PAL["green"]]
# the green-land map needs a yellow third slot: a green arc vanishes into it, as a yellow one does into yellow land
BOLD_SLOT_COLOURS = [PAL["red"], PAL["blue"], PAL["yellow"]]
DEFAULT_ORIGIN = (35.2140, -80.9431)   # CLT
BLACK, WHITE, YELLOW, RED = PAL["black"], PAL["white"], PAL["yellow"], PAL["red"]


def slot_colours(map_style: str) -> list:
    return BOLD_SLOT_COLOURS if map_style == "bold" else SLOT_COLOURS


def _ink(colour: tuple) -> tuple:
    """Text on a slot colour: black on yellow, white on the others."""
    return BLACK if colour == YELLOW else WHITE
# map style -> (arc width, active arc width, white edge around each arc in px). The edge keeps the dark
# blue and green arcs apart from the coastlines on the real panel, where black and navy look alike.
SMOOTH_SHAPES = True                   # arcs and dots drawn at 4x and shrunk back (see smooth.py)
ARCS = {"borders": (2, 3, 0), "coast": (3, 4, 1), "soft": (3, 4, 1), "softer": (3, 4, 1), "bold": (3, 4, 2)}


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
    f, text = fonts.fit(role, text, size, maxw, min_size) if maxw else (fonts.get(role, fonts.snap(role, size, text)), text)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def _draw_map(img, trio, active, origin, style="borders"):
    colours = slot_colours(style)
    img.paste(basemap.get(style), (0, 0))
    arc_w, arc_w_active, arc_case = ARCS[style]
    d = _draw(img)
    clt = basemap.proj(*origin)
    for i, t in enumerate(trio):
        p = basemap.proj(*t.pos)
        mx, my = (clt[0] + p[0]) / 2, min(clt[1], p[1]) - abs(p[0] - clt[0]) * 0.25
        pts = [((1 - u) ** 2 * clt[0] + 2 * (1 - u) * u * mx + u * u * p[0],
                (1 - u) ** 2 * clt[1] + 2 * (1 - u) * u * my + u * u * p[1])
               for u in (k / 40 for k in range(41))]
        w = arc_w_active if i == active else arc_w
        if SMOOTH_SHAPES:
            if arc_case:
                smooth.stroke(img, pts, w + 2 * arc_case, WHITE)
            smooth.stroke(img, pts, w, colours[i])
        else:
            if arc_case:
                d.line(pts, fill=WHITE, width=w + 2 * arc_case)
            d.line(pts, fill=colours[i], width=w)
    for i, t in enumerate(trio):                       # dots on top of every arc
        p = basemap.proj(*t.pos)
        r = 9 if i == active else 7
        if SMOOTH_SHAPES:
            smooth.disk(img, p[0], p[1], r, BLACK)
            smooth.disk(img, p[0], p[1], r - 2, colours[i])
        else:
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=colours[i], outline=BLACK, width=2)
        _text(d, p, str(i + 1), "bold", 12, _ink(colours[i]), "mm")
    d.rectangle([clt[0] - 5, clt[1] - 5, clt[0] + 5, clt[1] + 5], fill=BLACK, outline=WHITE)


def _draw_list(img, d, trio, active, colours):
    rh = (H - MAPH) // 3
    for i, t in enumerate(trio):
        y = MAPH + i * rh
        on = i == active
        fg = WHITE if on else BLACK
        if on:
            d.rectangle([0, y, MAPW - 1, y + rh - 1], fill=BLACK)
        d.line([0, y, MAPW, y], fill=BLACK)
        cy = y + rh // 2
        if SMOOTH_SHAPES:
            smooth.disk(img, 24, cy, 12, WHITE if on else BLACK)
            smooth.disk(img, 24, cy, 10, colours[i])
        else:
            d.ellipse([12, cy - 12, 36, cy + 12], fill=colours[i], outline=WHITE if on else BLACK, width=2)
        _text(d, (24, cy), str(i + 1), "bold", 16, _ink(colours[i]), "mm")
        _text(d, (50, y + 36), t.name, "display", LIST_NAME[0], fg, "ls", maxw=LIST_NAME[1])
        sub = f"{t.country} · {fmt_dur(t.duration_min)}" if t.duration_min else t.country
        _text(d, (50, y + 63), sub, "bold", 16, fg, "ls", maxw=265, min_size=14)
        _text(d, (MAPW - 12, cy), f"${t.price:,}", "display", 52, fg, "rm", maxw=150)


def _draw_stamp(d, deal, top=200):
    """Red pill beside 'per person, round trip': a flat fill, no rotation, so it stays crisp (R5)."""
    text = f"{deal.pct}% below usual"
    f = fonts.get("bold", fonts.snap("bold", 15, text))
    w = int(d.textlength(text, font=f)) + 16
    d.rectangle([W - 12 - w, top, W - 12, top + 24], fill=PAL["red"])
    d.text((W - 12 - w // 2, top + 12), text, font=f, fill=WHITE, anchor="mm")


def _draw_poster(img, d, t, i, colours, window, origin_code, known_for, weather, deal=None, typical=None):
    d.rectangle([PX0, 0, W, 120], fill=colours[i])
    _text(d, (W - 10, 8), window_label(window), "bold", 16, _ink(colours[i]), "ra", maxw=PW - 20, min_size=12)
    _text(d, (PX0 + 12, 88), t.name, "display", POSTER_NAME[0], _ink(colours[i]), "ls", maxw=POSTER_NAME[1], min_size=POSTER_NAME[2])
    _text(d, (PX0 + 12, 112), t.country, "bold", 18, YELLOW if _ink(colours[i]) == WHITE else BLACK, "ls", maxw=PW - 24, min_size=16)
    _text(d, (PX0 + 12, 195), f"${t.price:,}", "display", 73, BLACK, "ls", maxw=PW - 24, min_size=40)   # 73: an even size, see fonts.sizes
    _text(d, (PX0 + 14, 218), "per person, round trip", "bold", 16, BLACK, "ls")
    if deal:
        _draw_stamp(d, deal)
    if known_for:
        for k, (text, icon) in enumerate(known_for[:3]):
            cy = KNOWN_Y0 + k * KNOWN_STEP
            ic = icons.load(icon) if icon else None
            if ic:
                img.paste(ic, (PX0 + 12, cy - ic.height // 2), ic)
            else:
                d.ellipse([PX0 + 20, cy - 4, PX0 + 28, cy + 4], fill=colours[i])
            _text(d, (PX0 + KNOWN_X, cy), text, "bold", 18, BLACK, "lm", maxw=KNOWN_W, min_size=16)
    else:                                              # S7: no cached text yet
        _text(d, (PX0 + 14, 250), f"{t.name}, {t.country}", "bold", 18, BLACK, "lm", maxw=PW - 28, min_size=16)
        _text(d, (PX0 + 14, 278), f"{fmt_dur(t.duration_min)} flight from {origin_code}", "bold", 18, BLACK, "lm",
              maxw=PW - 28, min_size=16)
    d.line([PX0 + 12, SEP_Y, W - 12, SEP_Y], fill=BLACK)
    if weather:
        _text(d, (PX0 + 14, WEATHER_Y), weather, "bold", 16, BLACK, "lm", maxw=PW - 28, min_size=13)
    if typical:                                        # V1 E2: under the current temperature, or in its place
        # stop short of the QR code, which starts at QR_X from y=348: a long month name shrinks the text a little
        _text(d, (PX0 + 14, TYPICAL_Y if weather else WEATHER_Y), typical, "bold", 16, BLACK, "lm",
              maxw=QR_X - PX0 - 18, min_size=12)
    # the fallback text above already gives the flight time, so do not repeat it
    flight = " · ".join(x for x in (fmt_dur(t.duration_min) if known_for else "", fmt_stops(t.stops)) if x)
    lines = [x for x in (flight, t.airline, f"{origin_code} to {t.code}") if x]
    for k, line in enumerate(lines):
        _text(d, (PX0 + 14, DETAILS_Y0 + k * 24), line, "bold", 16, BLACK, "lm", maxw=QR_X - PX0 - 20, min_size=13)
    if window:
        q = qr_image(flights_url(origin_code, t.code, window.start, window.end), 100)
        img.paste(q, (W - q.width - 8, 448 - q.height))


def _draw_scene_poster(img, d, t, i, colours, recipe, window, origin_code, known_for, weather, deal=None, typical=None):
    """V1 E4: the poster with a picture on top. Same facts as _draw_poster, without the item icons and the
    "CLT to XXX" line, which the QR code covers."""
    left = PX0 + 12
    img.paste(scene.draw(t.code, recipe), (PX0, 0))
    d.rectangle([PX0, scene.H, W, scene.H + 3], fill=BLACK)
    smooth.disk(img, PX0 + 24, 24, 15, WHITE)          # the same number as the map dot and list row
    smooth.disk(img, PX0 + 24, 24, 13, colours[i])
    _text(d, (PX0 + 24, 24), str(i + 1), "bold", 16, _ink(colours[i]), "mm")
    _text(d, (left, 226), t.name.upper(), "display", 54, BLACK, "ls", maxw=PW - 24, min_size=34)
    _text(d, (left + 2, 244), t.country.upper(), "bold", 15, BLACK, "ls", maxw=PW - 28, min_size=12)
    _text(d, (left, 299), f"${t.price:,}", "display", 56, RED, "ls", maxw=160, min_size=40)
    if deal:
        _draw_stamp(d, deal, top=262)
    sub = " · ".join(x for x in ("per person, round trip", window_label(window).replace("Priced for ", "")) if x)
    _text(d, (left + 2, 319), sub, "bold", 14, BLACK, "ls", maxw=PW - 28, min_size=11)
    d.line([left, SCENE_SEP_Y, W - 12, SCENE_SEP_Y], fill=BLACK)
    # weather runs the full width; everything from y=348 down stops short of the QR code
    narrow = QR_X - left - 8
    if weather:
        _text(d, (left + 2, 337), weather, "bold", 14, BLACK, "lm", maxw=PW - 28, min_size=12)
    if typical:
        _text(d, (left + 2, 355 if weather else 337), typical, "bold", 14, BLACK, "lm", maxw=narrow, min_size=12)
    lines = [text for text, _ in known_for[:3]] if known_for else [f"{fmt_dur(t.duration_min)} flight from {origin_code}"]
    for k, line in enumerate(lines):
        _text(d, (left + 2, 374 + k * 18), line, "bold", 15, BLACK, "lm", maxw=narrow, min_size=12)
    flight = " · ".join(x for x in (fmt_dur(t.duration_min) if known_for else "", fmt_stops(t.stops)) if x)
    for k, line in enumerate(x for x in (flight, t.airline) if x):
        _text(d, (left + 2, 428 + k * 16), line, "bold", 13, BLACK, "lm", maxw=narrow, min_size=11)
    if window:
        q = qr_image(flights_url(origin_code, t.code, window.start, window.end), 100)
        img.paste(q, (W - q.width - 8, 448 - q.height))


PW = W - PX0
LIST_NAME = (40, 265)                  # city name in the map-pane list: start size, width
POSTER_NAME = (60, PW - 24, 40)        # city name in the poster header: start size, width, smallest size


def name_fits(name: str) -> bool:
    """True when the city name shows in full in both places (list row and poster header), without an ellipsis."""
    return (fonts.fit("display", name, LIST_NAME[0], LIST_NAME[1])[1] == name
            and fonts.fit("display", name, POSTER_NAME[0], POSTER_NAME[1], POSTER_NAME[2])[1] == name)
QR_X = W - 8 - 100
KNOWN_X = 46                           # text starts this far into the poster pane, after a 28 px icon
KNOWN_W = PW - KNOWN_X - 12            # room for one "known for" line beside its icon
KNOWN_Y0, KNOWN_STEP = 240, 30         # centre of the first "known for" row, and the row spacing
SEP_Y = 320                            # rule between the "known for" rows and the weather
WEATHER_Y, TYPICAL_Y = 334, 353
DETAILS_Y0 = 384                       # first line of flight details (duration, airline, route)
SCENE_SEP_Y = 326                      # the rule on the poster with a picture


def render_screen(slot: int, trio=None, window=None, updated: str = "", stale: bool = False,
                  origin=DEFAULT_ORIGIN, origin_code: str = "CLT", content: dict | None = None,
                  weather: dict | None = None, deals: dict | None = None,
                  typical: dict | None = None, map_style: str = "borders", art: dict | None = None) -> Image.Image:
    """content: airport code -> [(text, icon_tag), ...] (up to 3). weather: airport code -> one line.
    deals: airport code -> deals.Deal, only for destinations that earned a stamp.
    typical: airport code -> 'Usually 50–64°F in March' (climate.lines).
    map_style: "bold" (blue sea, green land, black coast with white halo), "borders" (white land, country borders), "coast" (yellow land, thick black coastline), or "soft" / "softer"
    (yellow land with no outline, the shore dissolving into the sea).
    art: airport code -> scene recipe (scene.load()); a destination without one keeps the plain poster."""
    if map_style not in basemap.STYLES:                # a typo in config.toml must not stop the screen drawing
        log.warning("unknown map_style %r; using 'borders'", map_style)
        map_style = "borders"
    img = Image.new("RGB", (W, H), WHITE)
    d = _draw(img)
    if trio:
        active = (slot - 1) % len(trio)
        _draw_map(img, trio, active, origin, map_style)
        d = _draw(img)
        colours = slot_colours(map_style)
        _draw_list(img, d, trio, active, colours)
        d.line([MAPW, 0, MAPW, H], fill=BLACK, width=2)
        t = trio[active]
        facts = ((content or {}).get(t.code), (weather or {}).get(t.code), (deals or {}).get(t.code),
                 (typical or {}).get(t.code))
        recipe = (art or {}).get(t.code)
        if recipe:
            _draw_scene_poster(img, d, t, active, colours, recipe, window, origin_code, *facts)
        else:
            _draw_poster(img, d, t, active, colours, window, origin_code, *facts)
    else:                                              # R10: same layout, no prices
        img.paste(basemap.get(map_style), (0, 0))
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
    _text(d, (PX0 + (26 if stale else 12), 466), f"Updated {updated}" if updated else "Not updated yet", "bold", 16,
          BLACK, "lm")
    return quantize(img)
