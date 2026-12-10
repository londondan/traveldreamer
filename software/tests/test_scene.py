import hashlib
from datetime import date

import pytest

from traveldreamer import content, scene
from traveldreamer.config import Window, load_config
from traveldreamer.deals import Deal
from traveldreamer.fares import merge_unique
from traveldreamer.palette import PALETTE, colours_used, quantize
from traveldreamer.render import render_screen
from traveldreamer.simulate_year import load_fixture_regions

CFG = load_config()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
WINDOW = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
RECIPE = "sky=white sun=red,244,52,34 land=hills,green town=houses,red front=water hero=tram"


@pytest.fixture(scope="module")
def trio():
    by_region = load_fixture_regions(ORIGIN)
    return merge_unique(by_region[r] for r in ("europe", "asia"))[:3]


def test_every_line_in_the_file_is_understood():
    lines = [x for x in scene.PATH.read_text().splitlines() if x.strip() and not x.startswith("#")]
    assert len(scene.load()) == len(lines) >= 10
    assert set(scene.load()) <= set(content.load())


@pytest.mark.parametrize("code", sorted(scene.load()))
def test_scene_uses_panel_colours_and_repeats_exactly(code):
    recipe = scene.load()[code]
    img = scene.draw(code, recipe)
    assert img.size == (scene.W, scene.H) and colours_used(img) <= set(PALETTE)
    assert quantize(img).tobytes() == img.tobytes()
    digest = lambda im: hashlib.sha256(im.tobytes()).hexdigest()
    assert digest(scene.draw(code, recipe)) == digest(img)             # R9: no needless refresh


@pytest.mark.parametrize("bad", ["", "sky=white front=water", "sky=pink front=water hero=tram",
                                 "sky=white front=lava hero=tram", "sky=white front=water hero=tram hero=boat",
                                 "sky=white sun=red,a,1,2 front=water hero=tram",
                                 "sky=white land=hills front=water hero=tram"])
def test_bad_recipe_is_skipped(bad):
    assert scene.parse(f"AAA: {bad}\nLIS: {RECIPE}\n").keys() == {"LIS"}


def test_poster_changes_only_for_a_city_with_a_recipe(trio):
    plain = render_screen(1, trio, WINDOW, "x")
    art = {trio[0].code: scene.parse_recipe(RECIPE)}
    pictured = render_screen(1, trio, WINDOW, "x", art=art)
    assert pictured.tobytes() != plain.tobytes() and colours_used(pictured) <= set(PALETTE)
    assert pictured.crop((0, 0, 480, 480)).tobytes() == plain.crop((0, 0, 480, 480)).tobytes()   # map pane untouched
    assert render_screen(2, trio, WINDOW, "x", art=art).tobytes() == render_screen(2, trio, WINDOW, "x").tobytes()


def test_pictured_poster_with_everything_and_with_nothing(trio):
    code = trio[0].code
    art = {code: scene.parse_recipe(RECIPE)}
    full = render_screen(1, trio, WINDOW, "Dec 1, 3:00 AM", True, ORIGIN, "CLT",
                         {code: [("Custard tarts", "food")] * 3}, {code: "Now 61°F there · 52°F in Charlotte"},
                         {code: Deal(18, 600, 6)}, {code: "Usually 51–64°F in March"}, art=art)
    bare = render_screen(1, trio, None, "", art=art)
    for img in (full, bare):
        assert img.size == (800, 480) and colours_used(img) <= set(PALETTE)
