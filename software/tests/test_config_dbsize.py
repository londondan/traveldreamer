import logging
import shutil
from datetime import date, datetime
from pathlib import Path

import pytest

from traveldreamer import dbsize
from traveldreamer.config import ROOT, Window, load_config
from traveldreamer.config_check import ConfigError, load_checked, problem_key, validate
from traveldreamer.db import connect

NOW = datetime(2027, 1, 10, 12, 0)


def cfg():
    return load_config()


def errors_for(**changes):
    c = cfg()
    for path, value in changes.items():
        *parents, key = path.split("__")
        d = c
        for p in parents:
            d = d[p]
        d[key] = value
    return validate(c)[0]


def test_the_shipped_config_is_clean():
    assert validate(cfg()) == ([], [])


@pytest.mark.parametrize("change, fragment", [
    ({"selection__max_price": -5}, "max_price"),
    ({"selection__max_price": 0}, "max_price"),
    ({"selection__p_europe": 1.5}, "p_europe"),
    ({"selection__no_repeat_days": -1}, "no_repeat_days"),
    ({"schedule__timezone": "Mars/Olympus"}, "timezone"),
    ({"schedule__stale_after_hours": 0}, "stale_after_hours"),
    ({"fetch__source": "serpap"}, "fetch.source"),
    ({"fetch__areas": {"europe": "/m/02j9z", "atlantis": "/m/1"}}, "unknown regions"),
    ({"display__backend": "eink"}, "display.backend"),
    ({"display__width": 640}, "800 and 480"),
    ({"origin__code": "charlotte"}, "origin.code"),
    ({"origin__lat": 135}, "origin.lat"),
    ({"weather__source": "yahoo"}, "weather.source"),
    ({"windows": []}, "at least one"),
    ({"windows": [Window("Bad", date(2027, 3, 21), date(2027, 3, 14))]}, "before it starts"),
    ({"windows": [Window("A", date(2027, 3, 1), date(2027, 3, 10)), Window("B", date(2027, 3, 10), date(2027, 3, 20))]}, "overlap"),
])
def test_bad_settings_are_named(change, fragment):
    errs = errors_for(**change)
    assert errs and any(fragment in e for e in errs), errs


def test_serpapi_needs_region_ids():
    errs = errors_for(fetch__source="serpapi", fetch__areas={"europe": "/m/02j9z"})
    assert any("needs an id" in e for e in errs)


def test_unknown_map_style_is_only_a_warning():
    c = cfg()
    c["display"]["map_style"] = "cost"
    errors, warnings = validate(c)
    assert errors == [] and "cost" in warnings[0]


# ---- load_checked: keep the last good copy ----

@pytest.fixture
def files(tmp_path):
    live, good = tmp_path / "config.toml", tmp_path / "data" / "config.lastgood.toml"
    shutil.copy(ROOT / "config.toml", live)
    return live, good


def test_a_good_file_is_used_and_remembered(files):
    live, good = files
    c, problems = load_checked(live, good)
    assert problems == [] and good.read_bytes() == live.read_bytes() and c["selection"]["max_price"] == 1800


def test_a_bad_edit_runs_on_the_last_good_copy_and_logs_why(files, caplog):
    live, good = files
    load_checked(live, good)
    live.write_text(live.read_text().replace("max_price = 1800", "max_price = -1"))
    with caplog.at_level(logging.ERROR):
        c, problems = load_checked(live, good)
    assert c["selection"]["max_price"] == 1800 and problems and "max_price" in problems[0]
    assert "config rejected" in caplog.text and "last good config" in caplog.text
    assert "max_price = 1800" in good.read_text()                     # the good copy was not overwritten


def test_a_toml_syntax_error_is_also_survived(files):
    live, good = files
    load_checked(live, good)
    live.write_text("this is [not valid toml")
    c, problems = load_checked(live, good)
    assert c["selection"]["max_price"] == 1800 and "could not be read" in problems[0]


def test_a_fix_replaces_the_good_copy(files):
    live, good = files
    load_checked(live, good)
    live.write_text(live.read_text().replace("max_price = 1800", "max_price = 1500"))
    c, problems = load_checked(live, good)
    assert problems == [] and c["selection"]["max_price"] == 1500 and "max_price = 1500" in good.read_text()


def test_a_bad_file_with_no_good_copy_stops_with_a_clear_error(files):
    live, good = files
    live.write_text(live.read_text().replace("max_price = 1800", "max_price = -1"))
    with pytest.raises(ConfigError, match="no earlier good copy"):
        load_checked(live, good)


def test_the_same_problems_give_the_same_alert_key():
    assert problem_key(["a", "b"]) == problem_key(["a", "b"]) != problem_key(["a"])


# ---- H7: database size ----

class Fake:
    def __init__(self): self.sent = []
    def send(self, title, message, priority="default"): self.sent.append(title)


def test_size_levels_warn_at_80_and_100_percent_once_each(caplog):
    conn, n, c = connect(), Fake(), cfg()
    assert dbsize.check(conn, n, NOW, c, size_mb=79.9) == []
    with caplog.at_level(logging.WARNING):
        assert dbsize.check(conn, n, NOW, c, size_mb=80) == ["warn"]
    assert "80%" in caplog.text
    assert dbsize.check(conn, n, NOW, c, size_mb=85) == []
    assert dbsize.check(conn, n, NOW, c, size_mb=100) == ["full"]
    assert dbsize.check(conn, n, NOW, c, size_mb=120) == [] and len(n.sent) == 2


def test_megabytes_counts_the_wal_files_and_ignores_memory(tmp_path):
    db = tmp_path / "t.db"
    db.write_bytes(b"x" * 1_000_000)
    Path(f"{db}-wal").write_bytes(b"y" * 500_000)
    assert dbsize.megabytes(db) == 1.5 and dbsize.megabytes(":memory:") == 0 and dbsize.megabytes(tmp_path / "no") == 0


def test_a_nonsense_limit_falls_back_to_the_default():
    conn, n, c = connect(), Fake(), cfg()
    c["storage"] = {**c["storage"], "max_mb": -3, "warn_fraction": 7}
    assert dbsize.check(conn, n, NOW, c, size_mb=81) == ["warn"]


# ---- the tick entry point ----

def test_main_exits_cleanly_when_the_config_is_bad_and_there_is_no_good_copy(monkeypatch):
    from traveldreamer import tick as t

    def boom(*a, **k):
        raise ConfigError("nope")

    monkeypatch.setattr(t, "load_checked", boom)
    monkeypatch.setattr("sys.argv", ["tick"])
    with pytest.raises(SystemExit) as e:
        t.main()
    assert e.value.code == 1


def test_main_sends_one_phone_notice_when_it_falls_back(monkeypatch, tmp_path):
    from traveldreamer import tick as t
    c = cfg()
    c["storage"] = {"db_path": str(tmp_path / "t.db")}
    c["display"] = {**c["display"], "png_dir": str(tmp_path / "out")}
    n = Fake()
    conn_holder = {}
    monkeypatch.setattr(t, "load_checked", lambda: (c, ["selection.max_price must be a positive number"]))
    monkeypatch.setattr(t.alerts, "make_notifier", lambda cfg: n)
    monkeypatch.setattr("sys.argv", ["tick", "--now", "2026-12-01T15:00:00-05:00"])
    t.main()
    t.main()
    assert n.sent == ["Travel Dreamer: config.toml rejected"]
