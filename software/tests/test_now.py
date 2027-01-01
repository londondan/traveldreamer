from datetime import date, datetime

from traveldreamer import now, store
from traveldreamer.config import Window
from traveldreamer.db import connect
from traveldreamer.fares import make_destination

ORIGIN = (35.2140, -80.9431)


def seeded():
    conn = connect()
    w = Window("Spring", date(2027, 3, 14), date(2027, 3, 21))
    dests = [make_destination(ORIGIN, code=c, name=n, country=k, region="europe", price=p, lat=50, lon=10)
             for c, n, k, p in [("LIS", "Lisbon", "Portugal", 1677), ("PRG", "Prague", "Czechia", 824),
                                ("OSL", "Oslo", "Norway", 897)]]
    store.save_fares(conn, dests, store.upsert_window(conn, w), w, datetime(2027, 1, 10, 6), "europe")
    store.save_pick(conn, date(2027, 1, 10), [dests[2], dests[0], dests[1]])
    return conn


def test_lists_the_trio_in_slot_order_with_prices():
    assert now.report(seeded(), date(2027, 1, 10), ORIGIN).splitlines() == [
        "Picked Sun Jan 10, 2027 (today)",
        "  1. Oslo, Norway (OSL)  $897",
        "  2. Lisbon, Portugal (LIS)  $1,677",
        "  3. Prague, Czechia (PRG)  $824",
    ]


def test_says_how_old_an_earlier_pick_is():
    assert now.report(seeded(), date(2027, 1, 13), ORIGIN).startswith("Picked Sun Jan 10, 2027 (3 days old)")


def test_nothing_picked_yet():
    assert now.report(connect(), date(2027, 1, 10), ORIGIN) == "No destinations have been picked yet."
