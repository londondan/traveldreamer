import random
from datetime import date

import pytest

from traveldreamer.config import Window, load_config
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.fares import merge_unique
from traveldreamer.palette import PALETTE, colours_used
from traveldreamer.picker import PickerConfig, pick_day
from traveldreamer.render import fmt_stops, render_screen, window_label
from traveldreamer.simulate import simulate_day
from traveldreamer.simulate_year import load_fixture_regions

CFG = load_config()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
WINDOW = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))


@pytest.fixture(scope="module")
def trio():
    by_region = load_fixture_regions(ORIGIN)
    pool = merge_unique(by_region[r] for r in ("europe", "asia", "southamerica"))
    p = pick_day(pool, {}, date(2026, 12, 1), random.Random(5), PickerConfig.from_cfg(CFG), Exclusions.load())
    assert len(p.slots) == 3
    return list(p.slots)


def test_warming_up_size_and_palette():
    img = render_screen(1)
    assert img.size == (800, 480) and colours_used(img) <= set(PALETTE)


@pytest.mark.parametrize("slot", [1, 2, 3])
@pytest.mark.parametrize("stale", [False, True])
def test_full_screen_size_and_palette(trio, slot, stale):
    img = render_screen(slot, trio, WINDOW, "Dec 1, 3:00 AM", stale, ORIGIN, "CLT",
                        {trio[0].code: [("Hot springs", None), ("Northern lights", "aurora"), ("Fish soup", "food")]},
                        {trio[0].code: "Now 34°F in Reykjavik, 52°F in Charlotte"})
    assert img.size == (800, 480) and colours_used(img) <= set(PALETTE)


def test_slots_render_differently(trio):
    imgs = {s: render_screen(s, trio, WINDOW, "x").tobytes() for s in (1, 2, 3)}
    assert len(set(imgs.values())) == 3


def test_stale_dot_only_when_stale(trio):
    fresh = render_screen(1, trio, WINDOW, "x", False)
    stale = render_screen(1, trio, WINDOW, "x", True)
    assert fresh.tobytes() != stale.tobytes()
    assert stale.getpixel((496, 464)) == (200, 30, 30) and fresh.getpixel((496, 464)) != (200, 30, 30)


def test_two_pick_day_renders(trio):
    img = render_screen(3, trio[:2], WINDOW, "x")          # slot 3 wraps onto the 2 picks
    assert img.size == (800, 480)


def test_qr_corner_is_not_blank(trio):
    img = render_screen(1, trio, WINDOW, "x")
    box = img.crop((692, 340, 792, 448))
    assert len(box.getcolors()) == 2                       # black and white only: a QR code


def test_labels():
    assert window_label(WINDOW) == "Priced for Spring, Mar 14–21"
    assert window_label(Window("Winter", date(2027, 1, 28), date(2027, 2, 4))) == "Priced for Winter, Jan 28 – Feb 4"
    assert fmt_stops(0) == "Nonstop" and fmt_stops(1) == "1 stop" and fmt_stops(2) == "2 stops"


def test_unchanged_image_skips_refresh(tmp_path, trio):
    d = PngDisplay(tmp_path)
    assert d.show(render_screen(1, trio, WINDOW, "x")) is True
    assert d.show(render_screen(1, trio, WINDOW, "x")) is False       # same pixels: no refresh (R9)
    assert d.show(render_screen(2, trio, WINDOW, "x")) is True


def test_png_display_skip_and_numbering_survive_new_process(tmp_path, trio):
    assert PngDisplay(tmp_path).show(render_screen(1, trio, WINDOW, "x")) is True
    second = PngDisplay(tmp_path)                                      # a fresh process
    assert second.show(render_screen(1, trio, WINDOW, "x")) is False
    assert second.show(render_screen(2, trio, WINDOW, "x")) is True
    assert sorted(p.name for p in tmp_path.glob("refresh_*.png")) == ["refresh_0001.png", "refresh_0002.png"]


def test_full_day_writes_16_pngs(tmp_path):
    shown = simulate_day(date(2026, 12, 1), PngDisplay(tmp_path), CFG)
    assert len(shown) == 16 and [r.at.hour for r in shown][:4] == [0, 3, 7, 8]
    assert len(list(tmp_path.glob("refresh_*.png"))) == 16


def test_render_is_fast_enough_for_a_zero(trio):
    import platform
    import time
    t = time.perf_counter()
    for _ in range(3):
        render_screen(1, trio, WINDOW, "x")
    # 0.5 s on a laptop. The Zero W measured about 0.8 s (2026-12-21); one render an hour is no problem there,
    # so the budget on 32-bit ARM only catches a real blow-up, and the deploy gate stays usable on the Pi.
    budget = 5.0 if platform.machine().startswith("armv") else 0.5
    assert (time.perf_counter() - t) / 3 < budget
