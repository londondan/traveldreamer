from datetime import date, datetime, timedelta

import pytest

from traveldreamer import deals, history, store
from traveldreamer.config import Window, load_config
from traveldreamer.db import connect
from traveldreamer.fares import make_destination
from traveldreamer.palette import PALETTE, colours_used
from traveldreamer.render import render_screen

SPRING = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
SUMMER = Window("Summer", date(2027, 6, 13), date(2027, 6, 20))
START = datetime.fromisoformat("2026-12-01T09:00:00-05:00")


def dest(code="LIS", price=700):
    return make_destination((35.2, -80.9), code=code, name="Lisbon", country="Portugal", region="europe",
                            price=price, lat=38.7, lon=-9.1, stops=1, duration_min=480, airline="TAP", link="")


def seed(conn, prices, code="LIS", window=SPRING, start=START, step_days=1):
    """One fare per entry of `prices`, `step_days` apart, oldest first."""
    wid = store.upsert_window(conn, window)
    for i, p in enumerate(prices):
        store.save_fares(conn, [dest(code, p)], wid, window, start + timedelta(days=i * step_days), "europe")
    conn.commit()


@pytest.fixture
def conn():
    return connect(":memory:")


def test_no_history_no_deal(conn):
    seed(conn, [500])
    b = deals.baseline(conn, "LIS")
    assert b.days == 0 and b.median is None and b.pct() is None
    assert deals.deal_for(b) is None


def test_four_earlier_days_is_not_enough_five_is(conn):
    seed(conn, [1000] * 4 + [700])                  # 4 earlier days, today 30% below
    assert deals.deal_for(deals.baseline(conn, "LIS")) is None
    seed(conn, [1000] * 5 + [700])                  # 5 earlier days
    d = deals.deal_for(deals.baseline(conn, "LIS"))
    assert d and d.pct == 30 and d.median == 1000 and d.days == 5


def test_threshold_is_inclusive_and_pct_rounds_down(conn):
    seed(conn, [1000] * 5 + [850])                  # exactly 15% below
    assert deals.deal_for(deals.baseline(conn, "LIS")).pct == 15
    c2 = connect(":memory:")
    seed(c2, [1000] * 5 + [851])                    # 14.9% below: no stamp
    assert deals.deal_for(deals.baseline(c2, "LIS")) is None
    c3 = connect(":memory:")
    seed(c3, [1000] * 5 + [790])                    # 21% below
    assert deals.deal_for(deals.baseline(c3, "LIS")).pct == 21


def test_dearer_than_usual_is_not_a_deal(conn):
    seed(conn, [1000] * 5 + [1300])
    b = deals.baseline(conn, "LIS")
    assert b.pct() < 0 and deals.deal_for(b) is None


def test_same_day_refreshes_count_once(conn):
    wid = store.upsert_window(conn, SPRING)
    for h in range(10):                              # ten refreshes on one earlier day
        store.save_fares(conn, [dest(price=1000)], wid, SPRING, START + timedelta(hours=h), "europe")
    store.save_fares(conn, [dest(price=700)], wid, SPRING, START + timedelta(days=1), "europe")
    conn.commit()
    b = deals.baseline(conn, "LIS")
    assert b.days == 1 and deals.deal_for(b) is None


def test_todays_price_is_not_in_its_own_baseline(conn):
    wid = store.upsert_window(conn, SPRING)
    for i in range(5):
        store.save_fares(conn, [dest(price=1000)], wid, SPRING, START + timedelta(days=i), "europe")
    day5 = START + timedelta(days=5)
    store.save_fares(conn, [dest(price=900)], wid, SPRING, day5, "europe")                  # morning price
    store.save_fares(conn, [dest(price=700)], wid, SPRING, day5 + timedelta(hours=4), "europe")   # later refresh
    conn.commit()
    b = deals.baseline(conn, "LIS")
    assert b.price == 700 and b.median == 1000 and b.days == 5


def test_window_change_starts_fresh(conn):
    seed(conn, [1000] * 6, window=SPRING)
    seed(conn, [600], window=SUMMER, start=START + timedelta(days=6))     # same place, new window
    b = deals.baseline(conn, "LIS")
    assert b.days == 0 and deals.deal_for(b) is None


def test_lookback_ignores_old_days(conn):
    seed(conn, [1000] * 5, step_days=1)                                    # five days, then a long gap
    seed(conn, [700], start=START + timedelta(days=60))
    assert deals.baseline(conn, "LIS").days == 0
    assert deals.baseline(conn, "LIS", lookback_days=90).days == 5


def test_evening_fetch_stays_on_its_local_day(conn):
    wid = store.upsert_window(conn, SPRING)
    late = datetime.fromisoformat("2026-12-01T23:30:00-05:00")           # 04:30 UTC the next day
    store.save_fares(conn, [dest(price=1000)], wid, SPRING, late, "europe")
    store.save_fares(conn, [dest(price=900)], wid, SPRING, late + timedelta(hours=2), "europe")   # Dec 2, 01:30 local
    conn.commit()
    b = deals.baseline(conn, "LIS")
    assert b.day == date(2026, 12, 2) and b.days == 1


def test_config_can_turn_it_off_or_change_it(conn):
    seed(conn, [1000] * 5 + [700])
    b = deals.baseline(conn, "LIS")
    assert deals.deal_for(b, {"deals": {"enabled": False}}) is None
    assert deals.deal_for(b, {"deals": {"min_pct": 0.5}}) is None
    assert deals.deal_for(b, {"deals": {"min_days": 6}}) is None
    assert deals.deal_for(b, {"deals": {"min_pct": 0.3}}).pct == 30


def test_for_codes_only_returns_stamped(conn):
    seed(conn, [1000] * 5 + [700], code="LIS")
    seed(conn, [1000] * 5 + [990], code="MAD")
    assert set(deals.for_codes(conn, ["LIS", "MAD", "ZZZ"])) == {"LIS"}


def test_real_config_has_a_deals_section():
    s = deals.settings(load_config())
    assert s["enabled"] and 0 < s["min_pct"] < 1 and s["min_days"] >= 5


def test_report_lists_stamps_and_handles_empty(conn):
    assert "No destination has an earlier day" in history.report(conn)
    seed(conn, [1000] * 5 + [700])
    out = history.report(conn)
    assert "LIS" in out and "YES 30%" in out and "1 earn a stamp" in out


def test_stamp_renders_in_palette_and_changes_the_poster():
    cfg = load_config()
    t = dest("LIS", 1537)                                    # a four-digit price is the widest case
    origin = (cfg["origin"]["lat"], cfg["origin"]["lon"])
    plain = render_screen(1, [t], SPRING, "x", False, origin, "CLT")
    stamped = render_screen(1, [t], SPRING, "x", False, origin, "CLT", None, None, {"LIS": deals.Deal(18, 1900, 7)})
    assert colours_used(stamped) <= set(PALETTE)
    assert plain.tobytes() != stamped.tobytes()
