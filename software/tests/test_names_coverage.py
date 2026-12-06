from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from traveldreamer import content, coverage, store
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.fares import make_destination
from traveldreamer.render import name_fits
from traveldreamer.simulate_year import load_fixture_regions

CFG = load_config()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
NY = ZoneInfo("America/New_York")
SPRING = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))


def make(code, name, country="Portugal", price=700, lat=38.7, lon=-9.1):
    return make_destination(ORIGIN, code=code, name=name, country=country, region="europe", price=price,
                            lat=lat, lon=lon, stops=1, duration_min=480, airline="TAP", link="")


@pytest.mark.parametrize("raw,shown", [
    ("Tromsø Municipality", "Tromsø"),
    ("Federal Territory of Kuala Lumpur", "Kuala Lumpur"),
    ("Osaka Prefecture", "Osaka"),
    ("Greater Lisbon Metropolitan Area", "Greater Lisbon"),
    ("Mexico City", "Mexico City"),                 # "City" can be the real name
    ("Rhode Island", "Rhode Island"),
    ("Municipality", "Municipality"),               # nothing left to keep: leave it
    ("  Porto  ", "Porto"),
])
def test_clean_name(raw, shown):
    assert content.clean_name(raw) == shown


def test_rename_uses_content_name_first_then_cleans_the_rest(tmp_path):
    f = tmp_path / "k.txt"
    f.write_text("AAA Short Name: a [food]; b [art]; c [city]\n")
    out = content.rename([make("AAA", "Official Municipality"), make("BBB", "Other Municipality")], f)
    assert [d.name for d in out] == ["Short Name", "Other"]


def test_name_fits():
    assert name_fits("Tromsø") and name_fits("Washington, D.C.") and name_fits("Ho Chi Minh City")
    assert not name_fits("Federal Territory of Kuala Lumpur")


def test_no_shown_name_is_truncated_for_any_fixture_destination():
    shown = {d.name for d in content.rename([d for r in load_fixture_regions(ORIGIN).values() for d in r])}
    assert len(shown) > 100
    assert [n for n in sorted(shown) if not name_fits(n)] == []


def test_every_content_file_name_fits():
    assert [n for n in sorted(content.names().values()) if not name_fits(n)] == []


# ---- coverage report ----

def _db(*dests, when=None):
    conn = connect()
    wid = store.upsert_window(conn, SPRING)
    store.save_fares(conn, list(dests), wid, SPRING, when or datetime(2026, 12, 2, 3, 0, tzinfo=NY), "europe")
    conn.commit()
    return conn


HAVE = {"LIS": [("a", "food")] * 3}


def test_report_splits_eligible_and_priced_out_and_skips_the_rest():
    conn = _db(make("LIS", "Lisbon"),                                          # eligible, has text
               make("OPO", "Porto", price=650),                                # eligible, no text
               make("HND", "Tokyo", "Japan", price=2100, lat=35.5, lon=139.8),   # priced out, no text
               make("SVO", "Moscow", "Russia", price=900, lat=55.9, lon=37.4),   # excluded for ever
               make("RDU", "Raleigh", "United States", price=90, lat=35.9, lon=-78.8))   # too close
    a = coverage.analyse(conn, CFG, have=HAVE)
    assert [r["code"] for r in a["eligible"]] == ["OPO", "LIS"]                # missing text sorts first
    assert [r["code"] for r in a["priced_out"]] == ["HND"] and a["all"] == 5
    text = coverage.render(a)
    assert "2 eligible now" in text and "1 have text (50%)" in text
    assert "OPO  Porto, Portugal  $650" in text and "HND  Tokyo, Japan  $2,100  ($300 over)" in text
    assert "Moscow" not in text and "Raleigh" not in text


def test_report_all_covered():
    a = coverage.analyse(_db(make("LIS", "Lisbon")), CFG, have=HAVE)
    text = coverage.render(a)
    assert "(100%)" in text and "Eligible, no text: none." in text and "price cap, no text: none." in text


def test_report_only_looks_at_recent_fares():
    old = datetime(2026, 10, 1, 3, 0, tzinfo=NY)
    conn = _db(make("OPO", "Porto"), when=old)
    wid = store.upsert_window(conn, SPRING)
    store.save_fares(conn, [make("LIS", "Lisbon")], wid, SPRING, old + timedelta(days=60), "europe")
    conn.commit()
    assert [r["code"] for r in coverage.analyse(conn, CFG, have=HAVE)["eligible"]] == ["LIS"]
    assert {r["code"] for r in coverage.analyse(conn, CFG, days=90, have=HAVE)["eligible"]} == {"LIS", "OPO"}


def test_report_flags_a_name_that_would_be_cut_off():
    conn = _db(make("ZZZ", "The Extraordinarily Long Provider Name of a Destination", price=700))
    a = coverage.analyse(conn, CFG, have={})
    assert [r["code"] for r in a["bad_names"]] == ["ZZZ"]
    assert "Names too long" in coverage.render(a)


def test_report_with_no_fares():
    assert coverage.render(coverage.analyse(connect(), CFG, have={})) == "No fares stored yet."


def test_real_snapshot_has_text_for_every_eligible_and_priced_out_destination():
    """Guards the content file against the saved Dec 1-2 snapshot (the live pool will differ; use the report)."""
    from traveldreamer.exclusions import Exclusions
    from traveldreamer.picker import PickerConfig
    pc = PickerConfig.from_cfg(CFG)
    ex = Exclusions.load()
    far = [d for r in load_fixture_regions(ORIGIN).values() for d in r if d.dist >= pc.min_origin_km and not ex.blocks(d)]
    assert [d.code for d in far if d.code not in content.load()] == []
