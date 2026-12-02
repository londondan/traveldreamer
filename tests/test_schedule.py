from datetime import date

from traveldreamer.schedule import redraws_for_day


def test_sixteen_redraws_in_order():
    r = redraws_for_day(date(2026, 12, 1))
    assert len(r) == 16
    assert [x.at.hour for x in r] == [0, 3, 7, 8] + list(range(9, 21))
    assert [x.at for x in r] == sorted(x.at for x in r)


def test_slots_follow_section_7():
    r = {x.at.hour: x.slot for x in redraws_for_day(date(2026, 12, 1))}
    assert (r[0], r[3], r[7], r[8]) == (1, 1, 2, 3)
    assert [r[h] for h in range(9, 21)] == [1, 2, 3] * 4
    assert r[20] == 3  # stays up to midnight


def test_only_0300_picks_a_new_trio():
    assert [x.at.hour for x in redraws_for_day(date(2026, 12, 1)) if x.new_trio] == [3]
