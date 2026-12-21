from datetime import date

from traveldreamer.config import load_config
from traveldreamer.fares import make_destination
from traveldreamer.picker import PickerConfig, eligible, exclusion_reason, too_long
from traveldreamer.serpapi import SerpApiClient

ORIGIN = (35.2140, -80.9431)
CFG = load_config()


def dest(code, lat, lon, *, stops, minutes, price=700):
    return make_destination(ORIGIN, code=code, name=code, country="X", region="europe", price=price, lat=lat, lon=lon,
                            stops=stops, duration_min=minutes)


CUR = dict(code="CUR", lat=12.17, lon=-68.96)          # about 2,800 km: roughly 4 h nonstop
LIS = dict(code="LIS", lat=38.77, lon=-9.13)           # about 5,900 km: roughly 8 h nonstop


def test_nonstop_and_ordinary_one_stop_trips_pass():
    pc = PickerConfig()
    assert exclusion_reason(dest(**CUR, stops=0, minutes=255), pc) is None
    assert exclusion_reason(dest(**LIS, stops=1, minutes=766), pc) is None       # the saved CLT-LIS fare: 4 h in Philadelphia


def test_a_seventeen_hour_trip_to_curacao_is_ruled_out():
    why = exclusion_reason(dest(**CUR, stops=1, minutes=17 * 60), PickerConfig())
    assert why and "17h 00m" in why and "per stop" in why


def test_the_allowance_scales_with_stops_and_can_be_turned_off():
    two = dest(**LIS, stops=2, minutes=17 * 60)
    assert too_long(two, 5) is None and too_long(dest(**LIS, stops=1, minutes=17 * 60), 5)
    assert too_long(dest(**LIS, stops=1, minutes=40 * 60), 0) is None
    assert eligible([dest(**CUR, stops=1, minutes=17 * 60)], PickerConfig(layover_hours_per_stop=0))


def test_unknown_duration_or_stops_is_not_penalised_unfairly():
    assert too_long(make_destination(ORIGIN, code="X", name="X", country="X", region="europe", price=500, lat=12.17, lon=-68.96), 4) is None
    assert too_long(dest(**CUR, stops=None, minutes=17 * 60), 5)                  # unknown stops counts as one


def test_the_setting_comes_from_config_toml():
    assert PickerConfig.from_cfg(CFG).layover_hours_per_stop == CFG["selection"]["layover_hours_per_stop"] == 5


def test_the_explore_request_asks_for_at_most_the_configured_stops():
    seen = {}

    def fake(url, params):
        seen.clear()
        seen.update(params)
        return {"destinations": []}

    for max_stops, wanted in ((0, 1), (1, 2), (2, 3), (5, 3)):
        SerpApiClient("K", {}, "CLT", fake, max_stops=max_stops).explore("europe", date(2027, 3, 14), date(2027, 3, 21))
        assert seen["stops"] == wanted
    for off in (None, -1):
        SerpApiClient("K", {}, "CLT", fake, max_stops=off).explore("europe", date(2027, 3, 14), date(2027, 3, 21))
        assert "stops" not in seen
    assert CFG["fetch"]["max_stops"] == 1
