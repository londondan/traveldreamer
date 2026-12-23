import logging
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import basemap
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.fares import make_destination
from traveldreamer.palette import PAL, PALETTE, colours_used
from traveldreamer.preview import PANEL_LOOK, contact_sheet, side_by_side, simulate
from traveldreamer.render import render_screen, slot_colours
from traveldreamer.serpapi import FixtureClient
from traveldreamer.tick import tick

CFG = load_config()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
NY = ZoneInfo("America/New_York")
WINDOW = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))


def mk(code, name, lat, lon, price=700):
    return make_destination(ORIGIN, code=code, name=name, country="X", region="x", price=price, lat=lat, lon=lon,
                            stops=1, duration_min=480, airline="TAP", link="")


TRIO = [mk("LIS", "Lisbon", 38.7, -9.1), mk("HND", "Tokyo", 35.5, 139.8), mk("CPT", "Cape Town", -33.9, 18.6)]


def count(img, colour, box):
    return sum(1 for c in img.crop(box).getdata() if c == colour)


@pytest.mark.parametrize("style", sorted(basemap.STYLES))
@pytest.mark.parametrize("slot", [1, 2, 3])
def test_every_style_renders_in_the_palette(style, slot):
    img = render_screen(slot, TRIO, WINDOW, "x", False, ORIGIN, "CLT", map_style=style)
    assert img.size == (800, 480) and colours_used(img) <= set(PALETTE)


def test_warming_up_screen_uses_the_style_too():
    a, b = render_screen(1, map_style="borders"), render_screen(1, map_style="coast")
    assert a.tobytes() != b.tobytes() and colours_used(b) <= set(PALETTE)


def test_coast_map_has_yellow_land_and_no_country_borders():
    b, c = basemap.get("borders"), basemap.get("coast")
    box = (190, 40, 260, 90)                           # Europe
    assert count(c, PAL["yellow"], box) > 1000 and count(b, PAL["yellow"], box) == 0
    inland = (335, 45, 375, 68)                        # inner Asia: borders on the V0 map, plain land here
    assert count(b, PAL["black"], inland) > 0 and count(c, PAL["black"], inland) == 0


def test_coast_line_is_thick():
    img = basemap.get("coast")
    row = [img.getpixel((x, 117)) for x in range(200, 260)]     # from the Atlantic into Africa's west coast
    land = row.index(PAL["yellow"])
    assert row[land - 3:land] == [PAL["black"]] * 3


def test_third_slot_is_green_except_on_the_green_land_map():
    assert slot_colours("coast")[2] == slot_colours("borders")[2] == PAL["green"]
    assert slot_colours("bold")[2] == PAL["yellow"]


def test_unknown_style_falls_back_with_a_warning(caplog):
    with caplog.at_level(logging.WARNING):
        odd = render_screen(1, TRIO, WINDOW, "x", False, ORIGIN, "CLT", map_style="cost")
    assert odd.tobytes() == render_screen(1, TRIO, WINDOW, "x", False, ORIGIN, "CLT").tobytes()
    assert "unknown map_style" in caplog.text


def _white_edge_over_land(style):
    """Arc pixels over land that have white 2 px away where the bare map shows land: that white is the arc's edge."""
    overland = [mk("LAX", "Los Angeles", 34.05, -118.4)] + TRIO[1:]       # the first arc crosses the whole US
    img = render_screen(1, overland, WINDOW, "x", False, ORIGIN, "CLT", map_style=style)
    base = basemap.get(style)
    hits = 0
    for x in range(0, 480):
        for y in range(2, 248):
            if img.getpixel((x, y)) == PAL["red"] and base.getpixel((x, y)) == PAL["yellow"]:
                for dy in (-2, 2):
                    if img.getpixel((x, y + dy)) == PAL["white"] and base.getpixel((x, y + dy)) == PAL["yellow"]:
                        hits += 1
    return hits


def test_coast_style_draws_a_white_edge_around_arcs_and_borders_style_does_not():
    assert _white_edge_over_land("coast") > 50
    assert _white_edge_over_land("borders") == 0


def test_shipped_map_files_match_a_fresh_build():
    pytest.importorskip("shapefile")
    for name in basemap.STYLES:
        assert basemap.get(name).tobytes() == basemap.build_style(name).tobytes(), name


def _screen(tmp_path, style):
    cfg = load_config()
    cfg["storage"] = {"db_path": ":memory:"}
    cfg["display"] = {**cfg["display"], "map_style": style}
    tick(datetime(2026, 12, 1, 3, 0, tzinfo=NY), cfg, connect(), PngDisplay(tmp_path), FixtureClient(), Exclusions.load())
    return (tmp_path / "latest.png").read_bytes()


def test_config_chooses_the_style(tmp_path):
    assert _screen(tmp_path / "a", "coast") != _screen(tmp_path / "b", "borders")
    assert CFG["display"]["map_style"] in basemap.STYLES


# ---- the panel preview ----

def test_simulate_maps_each_pure_colour_and_leaves_others():
    img = render_screen(1, TRIO, WINDOW, "x", False, ORIGIN, "CLT", map_style="coast")
    sim = simulate(img)
    assert sim.size == img.size and set(PANEL_LOOK) == set(PALETTE)
    assert colours_used(sim) <= set(PANEL_LOOK.values())
    assert sim.getpixel((0, 0)) == PANEL_LOOK[img.getpixel((0, 0))]
    from PIL import Image
    odd = Image.new("RGB", (2, 2), (1, 2, 3))
    assert simulate(odd).getpixel((0, 0)) == (1, 2, 3)


def test_preview_sheets_have_the_expected_sizes():
    img = render_screen(1, TRIO, WINDOW, "x", False, ORIGIN, "CLT")
    assert side_by_side(img, gap=12).size == (800, 480 * 2 + 12)
    sheet = contact_sheet([("a", img), ("b", img), ("c", img)], cols=2, pad=10, label_h=20)
    assert sheet.size == (2 * 800 + 3 * 10, 2 * (480 + 20) + 3 * 10)


def test_soft_styles_have_no_black_and_fade_the_shore():
    coast, soft, softer = (basemap.get(s) for s in ("coast", "soft", "softer"))
    for m in (soft, softer):
        assert colours_used(m) == {PAL["white"], PAL["yellow"]}
    land = lambda m: sum(1 for c in m.getdata() if c == PAL["yellow"])
    assert land(soft) > land(coast) and land(softer) > land(soft)       # the fringe adds yellow dots in the sea
    mid_atlantic = (165, 80, 185, 110)           # about 60W-45W, 35N-20N
    assert count(soft, PAL["yellow"], mid_atlantic) == 0                 # open sea stays clean


def test_soft_fringe_is_a_checkerboard_one_pixel_from_land():
    pytest.importorskip("shapefile")
    outlined, soft = basemap.build(PAL["yellow"]), basemap.get("soft")      # the same shapes with a 1 px outline
    land = {(x, y) for x in range(480) for y in range(250) if outlined.getpixel((x, y)) != PAL["white"]}
    fringe = {(x, y) for x in range(480) for y in range(250)
              if soft.getpixel((x, y)) == PAL["yellow"]} - {p for p in land if soft.getpixel(p) == PAL["yellow"]}
    assert fringe
    for x, y in list(fringe)[:2000]:
        assert (x + y) % 2 == 0                                              # checkerboard phase
        assert any((x + dx, y + dy) in land for dx in (-1, 0, 1) for dy in (-1, 0, 1))   # touches land


def test_bold_map_is_blue_sea_green_land_with_a_black_coast_and_white_halo():
    img = basemap.get("bold")
    colours = {c for _, c in img.getcolors(100000)}
    assert colours == {PAL[n] for n in ("blue", "green", "yellow", "white", "black")}
    assert img.getpixel((5, 125)) == PAL["blue"]            # open Pacific
    assert img.getpixel((100, 70)) == PAL["green"]          # North America
    px = img.load()
    # walking east from the Atlantic into Africa's west coast crosses halo, then black, then land
    row = [px[x, 117] for x in range(200, 260)]
    assert PAL["black"] in row and PAL["white"] in row
