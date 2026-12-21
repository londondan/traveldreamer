from PIL import Image

from traveldreamer import fonts, icons, render
from traveldreamer.icons_build import TABLER


def test_every_tag_has_a_svg_source_and_a_28px_hard_edged_icon():
    for tag, name in TABLER.items():
        assert (icons.ICON_DIR / "svg" / f"{name}.svg").exists(), tag
        im = icons.load(tag)
        assert im.size == (28, 28), tag
        alpha = set(im.getchannel("A").getdata())
        assert alpha <= {0, 255} and 255 in alpha, tag
        assert {p[:3] for p in im.getdata() if p[3]} == {(0, 0, 0)}, tag


def test_other_sizes_are_still_hard_edged():
    im = icons.load("fish", 20)
    assert im.size == (20, 20) and set(im.getchannel("A").getdata()) <= {0, 255}


def test_missing_icon_is_none():
    assert icons.load("nope") is None and icons.load("") is None


def test_known_for_rows_do_not_touch_each_other_or_the_weather():
    last_bottom = render.KNOWN_Y0 + 2 * render.KNOWN_STEP + icons.ICON_SIZE // 2
    assert render.KNOWN_STEP >= icons.ICON_SIZE + 2
    assert last_bottom < render.SEP_Y < render.WEATHER_Y - 8
    assert render.TYPICAL_Y + 8 < render.DETAILS_Y0 - 8


def test_typical_weather_line_stops_before_the_qr_code():
    text = "Usually 86–106°F in September"
    f, shown = fonts.fit("bold", text, 16, render.QR_X - render.PX0 - 18, 12)
    assert shown == text and render.PX0 + 14 + f.getlength(text) <= render.QR_X
