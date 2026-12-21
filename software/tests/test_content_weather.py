from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from traveldreamer import content, fonts, icons, weather
from traveldreamer.config import load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.render import KNOWN_W
from traveldreamer.serpapi import FixtureClient
from traveldreamer.simulate_year import load_fixture_regions
from traveldreamer.tick import tick

CFG = load_config()
CFG["storage"] = {"db_path": ":memory:"}
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
NY = ZoneInfo("America/New_York")


def at(hour, minute=0):
    return datetime(2026, 12, 1, hour, minute, tzinfo=NY)


def test_fonts_are_bundled():
    assert fonts.bundled()


def test_every_content_line_parses_has_an_icon_and_fits():
    lines = [x for x in content.PATH.read_text().splitlines() if x.strip() and not x.startswith("#")]
    items = content.load()
    assert len(items) == len(lines)                      # nothing skipped, no duplicate codes
    for code, three in items.items():
        for text, tag in three:
            assert icons.load(tag) is not None, (code, tag)
            assert fonts.fit("bold", text, 18, KNOWN_W, 16)[1] == text, (code, text)     # the size the poster uses; no ellipsis


def test_every_fixture_destination_far_enough_has_content():
    far = CFG["selection"]["spread"]["min_origin_km"]
    codes = {d.code for rows in load_fixture_regions(ORIGIN).values() for d in rows
             if d.price <= CFG["selection"]["max_price"] and d.dist >= far}
    assert codes <= set(content.load())


def test_long_provider_names_are_replaced():
    rows = [d for r in load_fixture_regions(ORIGIN).values() for d in r if d.code == "KUL"]
    assert content.rename(rows[:1])[0].name == "Kuala Lumpur"


def test_bad_content_line_is_skipped():
    assert content.parse("AAA Town: one [food]; two [art]\nnonsense") == {}


def test_open_meteo_request_and_parsing():
    seen = {}

    def fake(url, params):
        seen.update(params)
        return [{"current": {"temperature_2m": 45.4}}, {"current": {"temperature_2m": 33.6}}]

    got = weather.OpenMeteoClient(fake).current({"CLT": ORIGIN, "KEF": (63.98, -22.6)})
    assert got == {"CLT": 45, "KEF": 34} and seen["temperature_unit"] == "fahrenheit"
    assert weather.lines(got, ["KEF"], "CLT", "Charlotte") == {"KEF": "Now 34°F there · 45°F in Charlotte"}


class FakeWeather:
    def __init__(self):
        self.calls, self.fail = 0, False

    def current(self, places):
        self.calls += 1
        if self.fail:
            raise OSError("offline")
        return {c: 50 + self.calls for c in places}


def test_weather_read_once_per_redraw_and_survives_outage():
    conn, w, places = connect(), FakeWeather(), {"CLT": ORIGIN}
    assert weather.temperatures(conn, w, places, at(7), at(7)) == {"CLT": 51}
    assert weather.temperatures(conn, w, places, at(7, 30), at(7)) == {"CLT": 51} and w.calls == 1
    w.fail = True
    assert weather.temperatures(conn, w, places, at(8), at(8)) == {"CLT": 51}      # recent reading
    assert weather.temperatures(conn, w, places, at(11), at(11)) == {}             # too old to call "now"


def test_tick_adds_content_and_weather_and_stays_idempotent(tmp_path):
    conn, disp, w = connect(), PngDisplay(tmp_path), FakeWeather()
    run = lambda t: tick(t, CFG, conn, disp, FixtureClient(), Exclusions.load(), w)
    assert run(at(3)).refreshed and w.calls == 1
    assert conn.execute("SELECT COUNT(*) FROM destination_content").fetchone()[0] == 3
    assert not run(at(3) + timedelta(minutes=20)).refreshed and w.calls == 1


def test_no_poster_repeats_an_icon_tag():
    """V1 C5: two lines with the same picture look like a mistake. A season hook takes the third line's place,
    so it must differ from the first two lines' icons as well."""
    for code, three in content.load().items():
        tags = [t for _, t in three]
        assert len(set(tags)) == 3, (code, tags)
    known = content.load()
    for (code, month), (_, tag) in content.load_hooks().items():
        assert code not in known or tag not in [t for _, t in known[code][:2]], (code, month, tag)
