import math

from PIL import Image, ImageChops

from traveldreamer import render, smooth
from traveldreamer.palette import PAL, PALETTE, colours_used

WHITE, RED, BLACK = PAL["white"], PAL["red"], PAL["black"]


def canvas(w=60, h=40):
    return Image.new("RGB", (w, h), WHITE)


def count(img, colour):
    return sum(1 for c in img.getdata() if c == colour)


def test_a_horizontal_stroke_is_exactly_as_thick_as_asked_along_its_whole_length():
    img = canvas()
    smooth.stroke(img, [(5, 20.5), (55, 20.5)], 3, RED)
    for x in range(8, 53):
        assert sum(1 for y in range(40) if img.getpixel((x, y)) == RED) == 3, x


def test_strokes_keep_their_area_on_average_for_any_angle():
    """A single pixel grid cannot be exact for every position, but averaged over positions it must be."""
    for (dx, dy, width) in ((30, 30, 4), (50, 20, 3), (20, 30, 5), (40, 0, 3)):
        counts = []
        for ox in (0.1, 0.35, 0.6, 0.85):
            for oy in (0.1, 0.35, 0.6, 0.85):
                img = canvas()
                smooth.stroke(img, [(5 + ox, 4 + oy), (5 + ox + dx, 4 + oy + dy)], width, RED)
                counts.append(count(img, RED))
        expected = math.hypot(dx, dy) * width + math.pi * width * width / 4
        assert abs(sum(counts) / len(counts) - expected) / expected < 0.04, (dx, dy, width)


def test_a_curve_is_as_even_as_a_straight_line_of_the_same_width():
    img = canvas(120, 60)
    arc = [(5 + 110 * k / 60, 50 - 40 * math.sin(math.pi * k / 60)) for k in range(61)]
    smooth.stroke(img, arc, 3, RED)
    thick = []
    for x in range(20, 100):                                   # vertical run of red per column, where gentle
        thick.append(sum(1 for y in range(60) if img.getpixel((x, y)) == RED))
    assert min(thick) >= 3 and max(thick) <= 5, (min(thick), max(thick))


def test_only_flat_palette_colours_appear():
    img = canvas()
    smooth.stroke(img, [(3, 3), (30, 12), (55, 35)], 3, RED)
    smooth.disk(img, 30, 20, 7, BLACK)
    smooth.disk(img, 30, 20, 5, RED)
    assert colours_used(img) == {WHITE, RED, BLACK} <= set(PALETTE)


def test_a_disk_is_round_symmetric_and_the_right_size():
    img = canvas(40, 40)
    smooth.disk(img, 20, 20, 8, BLACK)
    assert ImageChops.difference(img, img.transpose(Image.FLIP_LEFT_RIGHT)).getbbox() is None
    assert ImageChops.difference(img, img.transpose(Image.FLIP_TOP_BOTTOM)).getbbox() is None
    assert abs(count(img, BLACK) - math.pi * 64) / (math.pi * 64) < 0.08


def test_shapes_off_the_edge_are_clipped_and_far_away_pixels_untouched():
    img = canvas()
    smooth.disk(img, -3, -3, 8, RED)                            # partly outside
    smooth.stroke(img, [(-20, 5), (80, 5)], 3, RED)             # runs off both sides
    assert count(img, RED) > 0
    far = canvas()
    smooth.disk(far, 100, 100, 5, RED)                          # wholly outside: nothing happens
    smooth.stroke(far, [(200, 200), (300, 300)], 3, RED)
    assert ImageChops.difference(far, canvas()).getbbox() is None


def test_a_shape_changes_only_pixels_near_it():
    img = canvas(100, 100)
    smooth.disk(img, 50, 50, 6, RED)
    box = ImageChops.difference(img, canvas(100, 100)).getbbox()
    assert box[0] >= 43 and box[2] <= 57 and box[1] >= 43 and box[3] <= 57


def test_the_screen_uses_them_and_still_only_the_six_colours():
    from datetime import date
    from traveldreamer.config import Window, load_config
    from traveldreamer.fares import make_destination
    cfg = load_config()
    o = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    t = [make_destination(o, code=c, name=c, country="X", region="x", price=700, lat=la, lon=lo, stops=1,
                          duration_min=480, airline="TAP", link="") for c, la, lo in
         (("LIS", 38.7, -9.1), ("HND", 35.5, 139.8), ("CPT", -33.9, 18.6))]
    w = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
    render.SMOOTH_SHAPES = True
    on = render.render_screen(2, t, w, "x", False, o, "CLT", map_style="coast")
    render.SMOOTH_SHAPES = False
    try:
        off = render.render_screen(2, t, w, "x", False, o, "CLT", map_style="coast")
    finally:
        render.SMOOTH_SHAPES = True
    assert on.tobytes() != off.tobytes() and colours_used(on) <= set(PALETTE)
