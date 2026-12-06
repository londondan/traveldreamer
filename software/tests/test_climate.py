import logging
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import climate, content, fonts
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.render import KNOWN_W, PW
from traveldreamer.serpapi import FixtureClient
from traveldreamer.tick import tick

CFG = load_config()
NY = ZoneInfo("America/New_York")
SPRING = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
WINTER = Window("Winter", date(2027, 1, 24), date(2027, 1, 31))


def test_parse_and_lines(tmp_path):
    f = tmp_path / "t.txt"
    f.write_text("# c\nLIS 03: 64 50 30\nLIS 10: 75 61 10\nTOS 01: 24 14 36\nCAI 03: 80 -5 0\n")
    assert climate.parse(f.read_text())[("LIS", 3)] == (64, 50, 30)
    assert climate.lines(["LIS", "TOS", "ZZZ"], SPRING, f) == {"LIS": "Usually 50–64°F in March"}
    assert climate.lines(["LIS", "TOS"], WINTER, f) == {"TOS": "Usually 14–24°F in January"}
    assert climate.lines(["LIS"], None, f) == {}


@pytest.mark.parametrize("bad", ["LIS 3: 64 50 30", "LIS 03: 64 50", "LIS 03: hot cold 3", "LIS 13: 64 50 30",
                                 "lis 03: 64 50 30", "LIS 03: 50 64 30", "LIS 03: 64 50 130"])
def test_bad_lines_are_skipped(bad, caplog):
    with caplog.at_level(logging.WARNING):
        assert climate.parse(bad) == {}
    assert "not understood" in caplog.text


def test_missing_file_gives_no_lines(tmp_path):
    assert climate.lines(["LIS"], SPRING, tmp_path / "none.txt") == {}


# ---- generating ----

def daily(rows):
    """rows: (date, high, low, rain mm) -> an archive 'daily' block."""
    return {"time": [r[0] for r in rows], "temperature_2m_max": [r[1] for r in rows],
            "temperature_2m_min": [r[2] for r in rows], "precipitation_sum": [r[3] for r in rows]}


def test_window_days():
    assert climate.window_days(SPRING) == {f"03-{d}" for d in range(14, 22)}
    assert climate.window_days(Window("Turn", date(2027, 12, 30), date(2028, 1, 2))) == {"12-30", "12-31", "01-01", "01-02"}


def test_summarise_averages_only_window_days_across_years():
    d = daily([("2024-03-13", 99, 99, 9),                       # outside the window
               ("2024-03-14", 60, 40, 0.0), ("2024-03-15", 70, 50, 2.0),
               ("2025-03-14", 64, 44, None), ("2025-03-22", 99, 99, 9)])
    assert climate.summarise(d, climate.window_days(SPRING)) == (65, 45, 33, 2)   # highs 60,70,64 and lows 40,50,44; 1 of 3 days wet


def test_summarise_skips_missing_days_and_returns_none_when_nothing_matches():
    d = daily([("2024-03-14", None, None, None), ("2024-03-15", 60, 40, 0)])
    assert climate.summarise(d, climate.window_days(SPRING)) == (60, 40, 0, 1)
    assert climate.summarise(daily([("2024-07-01", 80, 60, 0)]), climate.window_days(SPRING)) is None


class Api:
    """Fake archive API: counts calls, can fail the first N calls of a place with a given error."""
    def __init__(self, fail_first=None, error="HTTP Error 429: Too Many Requests"):
        self.calls, self.fail_first, self.error, self.seen = [], dict(fail_first or {}), error, {}

    def __call__(self, url, params):
        key = params["latitude"]
        self.calls.append(key)
        self.seen[key] = self.seen.get(key, 0) + 1
        if self.fail_first.get(key, 0) >= self.seen[key]:
            raise RuntimeError(self.error)
        base = 60 if key.startswith("38") else 30
        rows = [(f"{y}-{m:02d}-{d:02d}", base + m, base - 20 + m, 0.0)
                for y in (2023, 2024) for m in (1, 3, 6, 10) for d in range(1, 29)]
        return {"daily": daily(rows)}


WINDOWS = [WINTER, SPRING]


def test_generate_builds_a_row_per_destination_and_month():
    out, failed = climate.generate({"LIS": (38.77, -9.13), "TOS": (69.68, 18.92)}, WINDOWS, 2023, 2024,
                                   get_json=Api(), pause=0, say=lambda *_: None)
    assert failed == [] and set(out) == {("LIS", 1), ("LIS", 3), ("TOS", 1), ("TOS", 3)}
    assert out[("LIS", 1)] == (61, 41, 0) and out[("LIS", 3)] == (63, 43, 0) and out[("TOS", 3)] == (33, 13, 0)


def test_generate_waits_out_a_rate_limit_then_succeeds():
    api, sleeps = Api(fail_first={"38.7700": 2}), []
    import traveldreamer.climate as c
    real, c.time.sleep = c.time.sleep, sleeps.append
    try:
        out, failed = climate.generate({"LIS": (38.77, -9.13)}, [SPRING], 2023, 2024, get_json=api, pause=0,
                                       backoff=65, say=lambda *_: None)
    finally:
        c.time.sleep = real
    assert failed == [] and ("LIS", 3) in out and api.calls.count("38.7700") == 3 and sleeps[:2] == [65, 65]


def test_generate_gives_up_after_four_tries_and_carries_on():
    api, real = Api(fail_first={"38.7700": 99}, error="boom"), climate.time.sleep
    climate.time.sleep = lambda s: None
    try:
        out, failed = climate.generate({"LIS": (38.77, -9.13), "TOS": (69.68, 18.92)}, [SPRING], 2023, 2024,
                                       get_json=api, pause=0, say=lambda *_: None)
    finally:
        climate.time.sleep = real
    assert failed == ["LIS"] and ("TOS", 3) in out and api.calls.count("38.7700") == 4


def test_file_round_trip():
    table = {("LIS", 3): (64, 50, 30), ("ACC", 1): (89, 75, 17)}
    text = climate.render_file(table, 2018, 2025)
    assert climate.parse(text) == table and "CC BY 4.0" in text and "2018 to 2025" in text


# ---- the real file ----

def test_every_figure_is_plausible():
    table = climate.load()
    assert len(table) > 400
    for (code, month), (hi, lo, rain) in table.items():
        assert -60 <= lo <= hi <= 130 and 0 <= rain <= 100, (code, month, hi, lo, rain)


def test_every_destination_with_content_has_figures_for_every_window_month():
    months = {w.start.month for w in CFG["windows"]}
    have = {k for k in climate.load()}
    missing = [(c, m) for c in content.load() for m in sorted(months) if (c, m) not in have]
    assert missing == []


def test_every_line_fits_the_poster():
    f = fonts.get("body", 16)
    longest = max(climate.line(h, lo, "September") for (h, lo, _) in climate.load().values())
    assert f.getlength(longest) <= PW - 28, longest


# ---- on the screen ----

def _png(tmp_path, typical_weather):
    cfg = load_config()
    cfg["storage"] = {"db_path": ":memory:"}
    cfg["display"] = {**cfg["display"], "typical_weather": typical_weather}
    tick(datetime(2026, 12, 1, 3, 0, tzinfo=NY), cfg, connect(), PngDisplay(tmp_path), FixtureClient(), Exclusions.load())
    return (tmp_path / "latest.png").read_bytes()


def test_typical_line_reaches_the_screen_and_the_switch_turns_it_off(tmp_path):
    on, off = _png(tmp_path / "a", True), _png(tmp_path / "b", False)
    assert on != off
