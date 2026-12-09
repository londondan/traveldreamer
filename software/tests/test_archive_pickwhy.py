import logging
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from PIL import Image

from traveldreamer import archive, pickwhy, store
from traveldreamer.config import load_config
from traveldreamer.db import connect
from traveldreamer.display import PngDisplay
from traveldreamer.exclusions import Exclusions
from traveldreamer.picker import PickerConfig, pick_day
from traveldreamer.render import render_screen
from traveldreamer.serpapi import FixtureClient
from traveldreamer.simulate_year import load_fixture_regions
from traveldreamer.tick import tick

NY = ZoneInfo("America/New_York")
BASE = load_config()


def cfg_for(tmp_path, **archive_over):
    c = load_config()
    c["storage"] = {"db_path": ":memory:"}
    c["archive"] = {"dir": str(tmp_path / "arch"), **archive_over}
    return c


# ---- O2: archive ----

def img(colour=(255, 255, 255)):
    return Image.new("RGB", (800, 480), colour)


def test_save_names_the_file_by_date_time_slot_and_airports(tmp_path):
    c = cfg_for(tmp_path)
    p = archive.save(img(), datetime(2027, 1, 10, 9, 5, tzinfo=NY), 3, ["LIS", "HND", "CPT"], c)
    assert p.name == "2027-01-10_0905_slot3_LIS-HND-CPT.png" and Image.open(p).size == (800, 480)


def test_a_flat_screen_is_small(tmp_path):
    p = archive.save(render_screen(1), datetime(2027, 1, 10, 9, tzinfo=NY), 1, [], cfg_for(tmp_path))
    assert p.stat().st_size < 60_000                     # 16 a day for 30 days stays well under 30 MB


def test_old_files_are_deleted_by_the_date_in_their_name_and_others_are_left(tmp_path):
    c = cfg_for(tmp_path, keep_days=30)
    d = tmp_path / "arch"
    d.mkdir()
    for name in ("2026-12-01_0900_slot1_AAA.png", "2026-12-09_0900_slot1_BBB.png", "2026-12-10_0900_slot1_CCC.png",
                 "notes.png"):
        img().save(d / name)
    archive.save(img(), datetime(2027, 1, 8, 9, tzinfo=NY), 1, ["NEW"], c)       # cutoff: 2026-12-09
    left = sorted(p.name for p in d.iterdir())
    assert "2026-12-01_0900_slot1_AAA.png" not in left
    assert {"2026-12-09_0900_slot1_BBB.png", "2026-12-10_0900_slot1_CCC.png", "notes.png"} <= set(left)


def test_disabled_writes_nothing_and_a_failure_never_raises(tmp_path, caplog):
    assert archive.save(img(), datetime(2027, 1, 10, 9, tzinfo=NY), 1, [], cfg_for(tmp_path, enabled=False)) is None
    assert not (tmp_path / "arch").exists()
    blocker = tmp_path / "file"
    blocker.write_text("x")
    with caplog.at_level(logging.WARNING):
        assert archive.save(img(), datetime(2027, 1, 10, 9, tzinfo=NY), 1, [], cfg_for(tmp_path, dir=str(blocker / "sub"))) is None
    assert "screen archive failed" in caplog.text


def test_nonsense_keep_days_falls_back_to_30(caplog):
    with caplog.at_level(logging.ERROR):
        assert archive.settings({"archive": {"keep_days": 0}})["keep_days"] == 30
    assert "keep_days" in caplog.text


def test_tick_archives_only_screens_that_reached_the_panel(tmp_path):
    c, conn, ex = cfg_for(tmp_path), connect(), Exclusions.load()
    disp = PngDisplay(tmp_path / "out")
    r1 = tick(datetime(2026, 12, 1, 3, 0, tzinfo=NY), c, conn, disp, FixtureClient(), ex)
    files = sorted((tmp_path / "arch").glob("*.png"))
    assert r1.refreshed and len(files) == 1 and "slot" in files[0].name
    r2 = tick(datetime(2026, 12, 1, 3, 30, tzinfo=NY), c, conn, disp, FixtureClient(), ex)   # same screen: panel skipped
    assert not r2.refreshed and len(list((tmp_path / "arch").glob("*.png"))) == 1


def test_listing_and_contact_sheet(tmp_path):
    d = tmp_path / "arch"
    d.mkdir()
    for name in ("2027-01-10_0900_slot1_LIS-HND.png", "2027-01-10_1100_slot2_LIS-HND.png", "2027-01-11_0900_slot1_CPT.png"):
        img().save(d / name)
    es = archive.entries(d)
    assert [e[0].isoformat() + e[1] for e in es] == ["2027-01-110900", "2027-01-101100", "2027-01-100900"]
    assert es[1][3] == ["LIS", "HND"] and es[1][2] == 2
    sheet = archive.sheet(d, date(2027, 1, 10))
    assert sheet is not None and sheet.width > 800 and archive.sheet(d, date(2027, 2, 1)) is None


# ---- O3: pick-why ----

DAY = date(2026, 12, 1)


@pytest.fixture(scope="module")
def stocked(tmp_path_factory):
    c = load_config()
    c["storage"] = {"db_path": ":memory:"}
    c["archive"] = {"enabled": False}
    conn = connect()
    tick(datetime(2026, 12, 1, 3, 0, tzinfo=NY), c, conn, PngDisplay(tmp_path_factory.mktemp("out")), FixtureClient(),
         Exclusions.load())
    return conn, c


def test_the_replay_reproduces_the_stored_pick(stocked):
    conn, c = stocked
    text = pickwhy.explain(conn, DAY, c)
    assert "the replay matches" in text and "Europe draw" in text and "ladder step 1" in text
    for code in store.pick_codes(conn, DAY):
        assert code in text.split("Replay:")[1]


def test_it_lists_why_destinations_were_ruled_out(stocked):
    conn, c = stocked
    text = pickwhy.explain(conn, DAY, c)
    assert "closer than 1500 km" in text and "over the $1800 price cap" in text and "on the never-show list" in text
    assert "ATL Atlanta" in text


def test_recently_shown_destinations_are_called_held_back(stocked):
    conn, c = stocked
    first = store.pick_codes(conn, DAY)
    conn.execute("INSERT INTO daily_pick(day, slot, destination_code) VALUES ('2026-11-25', 1, ?)", (first[0],))
    text = pickwhy.explain(conn, DAY, c)
    conn.execute("DELETE FROM daily_pick WHERE day='2026-11-25'")
    assert "held back, shown 6 days ago" in text and "the replay differs" in text


def test_a_day_with_no_fares_says_so(stocked):
    conn, c = stocked
    assert "No fares were stored" in pickwhy.explain(conn, date(2030, 1, 1), c)


def test_trace_does_not_change_the_pick():
    c = load_config()
    origin = (c["origin"]["lat"], c["origin"]["lon"])
    fares = [d for rows in load_fixture_regions(origin).values() for d in rows]
    pc, ex = PickerConfig.from_cfg(c), Exclusions.load()
    for n in range(40):
        day = date(2027, 1, 1) + timedelta(days=n)
        plain = pick_day(fares, {}, day, random.Random(f"{day}:pick"), pc, ex)
        trace = []
        traced = pick_day(fares, {}, day, random.Random(f"{day}:pick"), pc, ex, trace)
        assert [d.code for d in plain.slots] == [d.code for d in traced.slots] and plain.level == traced.level
        assert trace and trace[0].startswith("Europe draw")
