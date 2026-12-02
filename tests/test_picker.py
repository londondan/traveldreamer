import random
from datetime import date, timedelta

import pytest

from traveldreamer.config import load_config
from traveldreamer.exclusions import Exclusions
from traveldreamer.fares import make_destination
from traveldreamer.geo import bearing_gap
from traveldreamer.picker import EUROPE, PickerConfig, eligible, pick_day, regions_for_day
from traveldreamer.simulate_year import load_fixture_regions, simulate_year
from traveldreamer.spread import SpreadRule

CFG = load_config()
ORIGIN = (CFG["origin"]["lat"], CFG["origin"]["lon"])
PC = PickerConfig.from_cfg(CFG)
EX = Exclusions.load()
TODAY = date(2027, 1, 1)


def D(code, region, lat, lon, price=800, country="Testland"):
    return make_destination(ORIGIN, code=code, name=code, country=country, region=region,
                            price=price, lat=lat, lon=lon)


# Real-ish spread: London (E), Tokyo (NE-ish far), Lima (S), Cape Town, Sydney
LON = D("LHR", "europe", 51.5, -0.13)
CDG = D("CDG", "europe", 48.9, 2.4)
TYO = D("HND", "asia", 35.5, 139.8)
LIM = D("LIM", "southamerica", -12.0, -77.1)
CPT = D("CPT", "africa", -33.9, 18.6)
SYD = D("SYD", "asia", -33.9, 151.2)
ALL = [LON, CDG, TYO, LIM, CPT, SYD]


def test_spread_rule_basics():
    r = SpreadRule()
    assert r.ok(LON, TYO) and r.ok(LON, LIM)
    assert not r.ok(LON, CDG)                     # 400 km apart: below the 3,500 km floor
    assert r.required_gap(2000) == 60
    assert r.required_gap(5600) == pytest.approx(0)
    assert r.required_gap(10000) == 0
    assert r.distance_only().ok(LON, TYO)


def test_eligible_applies_price_cap_distance_and_exclusions():
    cheap_far = D("AAA", "asia", 35, 139)
    pricey = D("BBB", "asia", 35, 139, price=1801)
    domestic = D("CCC", "northamerica", 33.7, -84.4)       # Atlanta: under 1,500 km
    banned = D("DDD", "asia", 35, 139, country="Russia")
    mex = D("CUN", "northamerica", 21.0, -86.9)
    ex = Exclusions(frozenset({"Russia"}), frozenset({"CUN"}))
    out = eligible([cheap_far, pricey, domestic, banned, mex], PC, ex)
    assert out == [cheap_far]
    assert [d.code for d in eligible([pricey], PickerConfig(max_price=1801))] == ["BBB"]  # cap is configurable


def test_exclusion_file_loads_and_blocks():
    assert "Russia" in EX.countries and "Haiti" in EX.countries
    assert EX.blocks(D("X", "asia", 0, 0, country="Iran"))


def test_europe_pick_is_slot_one_on_europe_day():
    cfg = PickerConfig(p_europe=1.0)
    for seed in range(30):
        p = pick_day(ALL, {}, TODAY, random.Random(seed), cfg)
        assert p.europe_day and len(p.slots) == 3
        assert p.slots[0].region == EUROPE or p.level > 0   # slot 1 is the last-picked ("Europe") pick
        assert all(SpreadRule().ok(a, b) or p.level > 0
                   for i, a in enumerate(p.slots) for b in p.slots[i + 1:])


def test_no_europe_on_non_europe_day():
    cfg = PickerConfig(p_europe=0.0)
    far = [TYO, LIM, CPT, SYD, D("EZE", "southamerica", -34.8, -58.5), D("NBO", "africa", -1.3, 36.9)]
    p = pick_day(far, {}, TODAY, random.Random(1), cfg)
    assert not p.europe_day and len(p.slots) == 3 and p.level == 0


def test_repeat_avoidance_uses_last_shown():
    cfg = PickerConfig(p_europe=1.0)
    last = {d.code: TODAY - timedelta(days=5) for d in (TYO, SYD)}   # recently shown
    for seed in range(20):
        p = pick_day(ALL, last, TODAY, random.Random(seed), cfg)
        if p.level == 0:
            assert not {d.code for d in p.slots} & set(last)
    # 30 days later they are fair game again
    later = TODAY + timedelta(days=30)
    seen = {d.code for s in range(60) for d in pick_day(ALL, last, later, random.Random(s), cfg).slots}
    assert {"HND", "SYD"} & seen


def test_ladder_relaxes_repeats_before_giving_up():
    cfg = PickerConfig(p_europe=1.0)
    last = {d.code: TODAY for d in ALL}               # everything shown today
    p = pick_day(ALL, last, TODAY, random.Random(0), cfg)
    assert len(p.slots) == 3 and p.level >= 2         # repeats allowed rung


def test_ladder_ends_in_two_picks_then_none():
    cfg = PickerConfig(p_europe=1.0)
    two = [TYO, LIM]                                  # no Europe, only two destinations
    p = pick_day(two, {}, TODAY, random.Random(0), cfg)
    assert len(p.slots) == 2 and p.level == 5
    assert pick_day([TYO], {}, TODAY, random.Random(0), cfg).slots == ()


def test_price_cap_and_exclusions_never_relax():
    cfg = PickerConfig(p_europe=1.0)
    ex = Exclusions(frozenset({"Banned"}), frozenset())
    bad = [D("B1", "asia", 35.5, 139.8, country="Banned"), D("B2", "southamerica", -12, -77, price=5000)]
    assert pick_day(bad + [LON], {}, TODAY, random.Random(0), cfg, ex).slots == ()


def test_regions_for_day_is_europe_plus_two_distinct():
    for s in range(20):
        r = regions_for_day(random.Random(s))
        assert r[0] == EUROPE and len(set(r)) == 3


def test_deterministic_for_a_seed():
    a = pick_day(ALL, {}, TODAY, random.Random(7), PC)
    b = pick_day(ALL, {}, TODAY, random.Random(7), PC)
    assert a == b


# ---- acceptance item 3: a year of picks from the real fixtures ----
@pytest.fixture(scope="module")
def year():
    by_region = load_fixture_regions(ORIGIN)
    return simulate_year(by_region, PC, EX, days=365, seed=3)


def test_year_shows_three_picks_nearly_every_day(year):
    three = sum(len(p.slots) == 3 for p in year)
    assert three >= 360
    assert all(len(p.slots) >= 2 for p in year)


def test_year_two_pick_days_only_after_ladder_exhausted(year):
    assert all(p.level == 5 for p in year if len(p.slots) < 3)


def test_year_strict_days_respect_spread_and_exclusions(year):
    rule = PC.spread
    for p in year:
        for d in p.slots:
            assert d.price <= PC.max_price and not EX.blocks(d)
        if p.level == 0:
            for i, a in enumerate(p.slots):
                for b in p.slots[i + 1:]:
                    assert rule.ok(a, b)


def test_year_europe_share_near_p_europe(year):
    share = sum(any(d.region == EUROPE for d in p.slots) for p in year) / len(year)
    assert 0.7 <= share <= 0.92
