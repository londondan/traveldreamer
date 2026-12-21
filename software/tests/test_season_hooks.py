import logging
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import content, fonts, icons
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.render import KNOWN_W
from traveldreamer.serpapi import FixtureClient
from traveldreamer.tick import tick

CFG = load_config()
NY = ZoneInfo("America/New_York")
SPRING = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
FALL = Window("Fall", date(2027, 10, 1), date(2027, 10, 8))
THREE = [("Old town", "city"), ("Fish soup", "fish"), ("Hot springs", "spa")]


def test_parse_hooks():
    h = content.parse_hooks("# c\n\nLIS 03: Almond blossom [garden]\nLIS 10: Warm sea [swim]\n")
    assert h == {("LIS", 3): ("Almond blossom", "garden"), ("LIS", 10): ("Warm sea", "swim")}


@pytest.mark.parametrize("bad", ["LIS 3: one [garden]", "LIS 13: one [garden]", "LIS 00: one [garden]",
                                 "lis 03: one [garden]", "LIS 03: no icon", "LIS 03 one [garden]", "nonsense"])
def test_bad_hook_lines_are_skipped(bad, caplog):
    with caplog.at_level(logging.WARNING):
        assert content.parse_hooks(bad) == {}
    assert "not understood" in caplog.text


def test_a_repeated_destination_and_month_keeps_the_first(caplog):
    with caplog.at_level(logging.WARNING):
        h = content.parse_hooks("LIS 03: first [garden]\nLIS 03: second [swim]")
    assert h == {("LIS", 3): ("first", "garden")} and "repeats" in caplog.text


def test_third_item_is_replaced_in_the_matching_month_only(tmp_path):
    f = tmp_path / "h.txt"
    f.write_text("LIS 03: Almond blossom [garden]\nLIS 10: Warm sea [swim]\n")
    known = {"LIS": THREE, "MAD": THREE}
    out = content.with_hooks(known, SPRING, f)
    assert out["LIS"] == THREE[:2] + [("Almond blossom", "garden")]
    assert out["MAD"] == THREE                                   # no hook for MAD
    assert content.with_hooks(known, FALL, f)["LIS"][2] == ("Warm sea", "swim")
    assert known["LIS"] == THREE                                 # input untouched


def test_no_window_no_hook_and_text_is_left_alone_without_three_items(tmp_path):
    f = tmp_path / "h.txt"
    f.write_text("LIS 03: Almond blossom [garden]\n")
    assert content.with_hooks({"LIS": THREE}, None, f) == {"LIS": THREE}
    assert content.with_hooks({"LIS": THREE[:2]}, SPRING, f) == {"LIS": THREE[:2]}


def test_missing_hooks_file_is_fine(tmp_path):
    assert content.with_hooks({"LIS": THREE}, SPRING, tmp_path / "none.txt") == {"LIS": THREE}


# ---- the real file ----

def _lines():
    return [x.strip() for x in content.HOOKS_PATH.read_text(encoding="utf-8").splitlines()
            if x.strip() and not x.lstrip().startswith("#")]


def test_every_hook_line_parses_and_none_repeat():
    assert len(content.load_hooks()) == len(_lines()) > 50


def test_every_hook_is_for_a_known_destination_and_a_real_window_month():
    months = {w.start.month for w in CFG["windows"]}
    known = content.load()
    for (code, month) in content.load_hooks():
        assert code in known, f"{code} has a hook but no known-for line"
        assert month in months, f"{code} {month:02d} is not the start month of any window"


def test_every_hook_has_an_icon_and_fits_on_one_line():
    for (code, month), (text, tag) in content.load_hooks().items():
        assert icons.load(tag) is not None, (code, month, tag)
        assert fonts.fit("bold", text, 18, KNOWN_W, 16)[1] == text, (code, month, text)


def test_hooks_cover_every_window_month():
    got = {m for (_, m) in content.load_hooks()}
    assert got >= {w.start.month for w in CFG["windows"]}


# ---- on the screen ----

def _screen(tmp_path, season_hooks):
    cfg = load_config()
    cfg["storage"] = {"db_path": ":memory:"}
    cfg["display"] = {**cfg["display"], "season_hooks": season_hooks}
    disp = PngDisplay(tmp_path)
    tick(datetime(2026, 12, 1, 3, 0, tzinfo=NY), cfg, connect(), disp, FixtureClient(), Exclusions.load())
    return (tmp_path / "latest.png").read_bytes()


def test_hook_reaches_the_screen_and_the_switch_turns_it_off(tmp_path, monkeypatch):
    plain = _screen(tmp_path / "a", False)
    # a hook file with a line for every destination in the March window, whichever three are picked
    f = tmp_path / "all.txt"
    f.write_text("\n".join(f"{c} 03: Marker line for tests [garden]" for c in content.load()))
    monkeypatch.setattr(content, "HOOKS_PATH", f)
    content.load_hooks.cache_clear()
    try:
        forced = _screen(tmp_path / "c", True)
        forced_off = _screen(tmp_path / "d", False)
    finally:
        content.load_hooks.cache_clear()
    assert forced != plain and forced_off == plain               # the marker line shows, and the switch hides it
