from datetime import datetime, timedelta

from traveldreamer.stale import is_stale

NOW = datetime(2026, 12, 1, 12, 0)


def test_fresh_and_stale():
    assert not is_stale(NOW - timedelta(hours=36), NOW)
    assert is_stale(NOW - timedelta(hours=36, seconds=1), NOW)


def test_never_fetched_is_not_stale():
    assert not is_stale(None, NOW)
