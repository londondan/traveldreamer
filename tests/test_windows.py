from datetime import date

import pytest

from traveldreamer.config import load_config
from traveldreamer.windows import NoWindowError, target_window

W = load_config()["windows"]


@pytest.mark.parametrize("today,expected", [
    (date(2026, 11, 30), "Spring"),   # winter starts in 55 days: too close
    (date(2026, 10, 26), "Winter"),   # Jan 24 is exactly 90 days away
    (date(2026, 10, 27), "Spring"),   # 89 days: just misses
    (date(2027, 1, 1), "Summer"),
    (date(2027, 7, 1), "Fall"),
])
def test_target_window(today, expected):
    assert target_window(today, W).name == expected


def test_runs_out_of_windows():
    with pytest.raises(NoWindowError):
        target_window(date(2027, 12, 1), W)
