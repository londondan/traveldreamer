import logging
from datetime import datetime, timedelta

import pytest

from traveldreamer import alerts, quota
from traveldreamer.config import load_config
from traveldreamer.db import connect
from traveldreamer.quota import HARD_CEILING, QuotaCounter, alert_levels, report

CFG = load_config()
NOW = datetime(2027, 1, 10, 12, 0)


class Fake:
    def __init__(self, fail=False):
        self.sent, self.fail = [], fail

    def send(self, title, message, priority="default"):
        if self.fail:
            raise OSError("offline")
        self.sent.append((title, message, priority))


# ---- R1: stale alert ----

def test_no_alert_before_36_hours_and_none_without_a_fetch_yet():
    conn, n = connect(), Fake()
    assert alerts.check_stale(conn, n, NOW - timedelta(hours=35, minutes=59), NOW, CFG) == []
    assert alerts.check_stale(conn, n, None, NOW, CFG) == [] and n.sent == []


def test_one_alert_at_36_hours_and_another_at_72_never_repeated():
    conn, n, last = connect(), Fake(), NOW - timedelta(hours=40)
    assert alerts.check_stale(conn, n, last, NOW, CFG) == [36]
    for hrs in (41, 50, 71):                                          # hourly ticks later: nothing new
        assert alerts.check_stale(conn, n, last, last + timedelta(hours=hrs), CFG) == []
    assert alerts.check_stale(conn, n, last, last + timedelta(hours=72), CFG) == [72]
    assert alerts.check_stale(conn, n, last, last + timedelta(hours=90), CFG) == []
    assert len(n.sent) == 2 and n.sent[1][2] == "high"


def test_a_later_outage_alerts_again():
    conn, n = connect(), Fake()
    first = NOW - timedelta(hours=40)
    alerts.check_stale(conn, n, first, NOW, CFG)
    recovered = NOW + timedelta(hours=1)                              # a fetch succeeded, then failed again
    alerts.check_stale(conn, n, recovered, recovered + timedelta(hours=37), CFG)
    assert len(n.sent) == 2


def test_a_failed_send_is_retried_next_tick_and_never_raises():
    conn, bad, good, last = connect(), Fake(fail=True), Fake(), NOW - timedelta(hours=40)
    assert alerts.check_stale(conn, bad, last, NOW, CFG) == []
    assert alerts.check_stale(conn, good, last, NOW + timedelta(hours=1), CFG) == [36]


def test_no_notifier_means_no_alerts():
    conn = connect()
    assert alerts.check_stale(conn, None, NOW - timedelta(hours=100), NOW, CFG) == []
    assert alert_levels(conn, None, NOW, CFG["quota"]) == []


def test_notifier_posts_plain_text_to_the_topic(monkeypatch):
    seen = {}

    class Resp:
        def read(self): return b""
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake_open(req, timeout):
        seen.update(url=req.full_url, body=req.data, title=req.get_header("Title"), prio=req.get_header("Priority"))
        return Resp()

    monkeypatch.setattr(alerts.urllib.request, "urlopen", fake_open)
    alerts.Notifier("https://ntfy.sh/", "secret-topic").send("T", "hello", "high")
    assert seen == {"url": "https://ntfy.sh/secret-topic", "body": b"hello", "title": "T", "prio": "high"}


def test_no_topic_means_off(monkeypatch):
    monkeypatch.delenv("NTFY_TOPIC", raising=False)
    monkeypatch.setattr("traveldreamer.config.load_env", lambda *a, **k: None)
    assert alerts.make_notifier(CFG) is None
    monkeypatch.setenv("NTFY_TOPIC", "abc")
    assert alerts.make_notifier(CFG).url == "https://ntfy.sh/abc"
    assert alerts.make_notifier({"alerts": {"enabled": False}}) is None


# ---- R3: quota ----

def use(conn, n, now=NOW, endpoint="explore:europe", ok=True):
    q = QuotaCounter(conn)
    for _ in range(n):
        q.record(now, endpoint, ok)


def test_alerts_at_70_and_90_percent_and_at_the_stop_once_each():
    conn, n, q = connect(), Fake(), CFG["quota"]
    use(conn, 174)
    assert alert_levels(conn, n, NOW, q) == []
    use(conn, 1)                                                      # 175 = 70% of 250
    assert alert_levels(conn, n, NOW, q) == [0.7] and alert_levels(conn, n, NOW, q) == []
    use(conn, 50)                                                     # 225: 90% (225) and the stop together
    assert alert_levels(conn, n, NOW, q) == [0.9, "stop"]
    assert alert_levels(conn, n, NOW, q) == []
    assert [m[2] for m in n.sent] == ["default", "default", "high"]


def test_levels_start_again_next_month():
    conn, n, q = connect(), Fake(), CFG["quota"]
    use(conn, 180)
    alert_levels(conn, n, NOW, q)
    feb = datetime(2027, 2, 10)
    use(conn, 180, feb)
    assert alert_levels(conn, n, feb, q) == [0.7]


@pytest.mark.parametrize("bad_stop", [2250, 10**9])
def test_a_config_typo_cannot_raise_the_stop_above_the_ceiling(bad_stop, caplog):
    with caplog.at_level(logging.ERROR):
        c = QuotaCounter.from_cfg(connect(), {"hard_stop": bad_stop, "monthly_limit": 250})
    assert c.hard_stop == HARD_CEILING and "safe ceiling" in caplog.text


@pytest.mark.parametrize("bad", [0, -5, "225", 22.5, None, True])
def test_nonsense_values_fall_back_instead_of_disabling_the_stop(bad, caplog):
    with caplog.at_level(logging.ERROR):
        c = QuotaCounter.from_cfg(connect(), {"hard_stop": bad, "monthly_limit": bad, "warn_fraction": 5})
    assert c.hard_stop == HARD_CEILING and c.limit == 250 and c.warn_at == 175
    assert "config quota" in caplog.text


def test_the_stop_can_be_lowered_and_actually_blocks():
    conn = connect()
    c = QuotaCounter.from_cfg(conn, {"hard_stop": 3, "monthly_limit": 250})
    use(conn, 3)
    with pytest.raises(quota.QuotaExceeded):
        c.check(NOW)


def test_report_lists_months_kinds_and_a_projection():
    conn = connect()
    use(conn, 20, datetime(2026, 12, 15))
    use(conn, 8, NOW)
    use(conn, 2, NOW, "insight:LIS")
    use(conn, 1, NOW, "explore:asia", ok=False)
    text = report(conn, NOW, CFG["quota"])
    assert "2027-01" in text and "2026-12" in text and "250 a month" in text and "stop at 225" in text
    assert "about" in text and "by month end" in text
    jan = [l for l in text.splitlines() if l.startswith("2027-01")][0].split()
    assert jan[1:6] == ["11", "4%", "9", "2", "1"]                    # used, % of stop, regions, insights, failed


def test_report_with_no_usage():
    assert "No searches recorded yet" in report(connect(), NOW, CFG["quota"])


# ---- through the hourly tick ----

def test_tick_sends_the_stale_alert_once_and_hourly_ticks_do_not_repeat_it(tmp_path):
    from zoneinfo import ZoneInfo
    from traveldreamer.display import PngDisplay
    from traveldreamer.exclusions import Exclusions
    from traveldreamer.serpapi import FixtureClient
    from traveldreamer.tick import tick
    NY = ZoneInfo("America/New_York")
    cfg = load_config()
    cfg["storage"] = {"db_path": ":memory:"}
    conn, n, ex = connect(), Fake(), Exclusions.load()
    first = datetime(2026, 12, 1, 3, 0, tzinfo=NY)
    tick(first, cfg, conn, PngDisplay(tmp_path), FixtureClient(), ex, notifier=n)
    assert n.sent == []                                               # fresh fares: nothing to say
    for h in range(37, 41):                                           # fetching hours are over: no new fares
        res = tick(first + timedelta(hours=h), cfg, conn, PngDisplay(tmp_path), FixtureClient(), ex, notifier=n)
    assert len(n.sent) == 1 and "stale" in n.sent[0][0] and res.stale
