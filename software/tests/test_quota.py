import logging
from datetime import datetime

import pytest

from traveldreamer.db import connect
from traveldreamer.quota import QuotaCounter, QuotaExceeded

NOW = datetime(2026, 12, 1, 3, 0)


def test_blocks_at_hard_stop():
    q = QuotaCounter(connect(), hard_stop=3)
    for _ in range(3):
        q.check(NOW)
        q.record(NOW, "explore")
    with pytest.raises(QuotaExceeded):
        q.check(NOW)


def test_resets_next_month():
    q = QuotaCounter(connect(), hard_stop=1)
    q.record(NOW, "explore")
    q.check(datetime(2027, 1, 1))  # no raise


def test_warns_at_70_percent(caplog):
    q = QuotaCounter(connect(), monthly_limit=10)
    with caplog.at_level(logging.WARNING):
        for _ in range(6):
            q.record(NOW, "explore")
        assert not caplog.records
        q.record(NOW, "explore")
        assert caplog.records
