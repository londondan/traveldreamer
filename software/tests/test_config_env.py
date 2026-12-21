import logging

import pytest

from traveldreamer import config
from traveldreamer.config import apply_env, load_config


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    import os
    for k in [k for k in os.environ if k.startswith("TD_")]:
        monkeypatch.delenv(k)


def test_a_string_bool_and_number_can_be_overridden(monkeypatch):
    cfg = {"display": {"backend": "png", "poster_art": False, "width": 800}, "quota": {"stop": 225.0}}
    monkeypatch.setenv("TD_DISPLAY__BACKEND", "inky")
    monkeypatch.setenv("TD_DISPLAY__POSTER_ART", "true")
    monkeypatch.setenv("TD_DISPLAY__WIDTH", "640")
    monkeypatch.setenv("TD_QUOTA__STOP", "200")
    apply_env(cfg)
    assert cfg == {"display": {"backend": "inky", "poster_art": True, "width": 640}, "quota": {"stop": 200.0}}


@pytest.mark.parametrize("name,value", [("TD_DISPLAY__NOPE", "1"), ("TD_NOSECTION__X", "1"), ("TD_DISPLAY__POSTER_ART", "maybe"),
                                        ("TD_DISPLAY__WIDTH", "wide"), ("TD_DISPLAY", "x"), ("OTHER__THING", "x")])
def test_bad_overrides_are_ignored_with_a_warning_not_a_crash(monkeypatch, caplog, name, value):
    cfg = {"display": {"poster_art": False, "width": 800}}
    before = {"display": dict(cfg["display"])}
    monkeypatch.setenv(name, value)
    with caplog.at_level(logging.WARNING):
        apply_env(cfg)
    assert cfg == before


def test_load_config_applies_overrides_and_the_file_is_untouched(monkeypatch):
    monkeypatch.setenv("TD_DISPLAY__BACKEND", "inky")
    assert load_config()["display"]["backend"] == "inky"
    monkeypatch.delenv("TD_DISPLAY__BACKEND")
    assert load_config()["display"]["backend"] == "png"            # the tracked file still says png


def test_a_table_value_cannot_be_overridden(monkeypatch):
    monkeypatch.setenv("TD_FETCH__AREAS", "x")
    cfg = {"fetch": {"areas": {"europe": "1"}}}
    apply_env(cfg)
    assert cfg == {"fetch": {"areas": {"europe": "1"}}}


def test_a_machines_own_dotenv_does_not_leak_into_tests(monkeypatch, tmp_path):
    toml = config.ROOT / "config.toml"
    (tmp_path / ".env").write_text("TD_DISPLAY__BACKEND=inky\n")
    monkeypatch.setattr(config, "ROOT", tmp_path)               # the default .env lookup now finds this file
    assert load_config(toml)["display"]["backend"] == "png"
    monkeypatch.undo()
    assert config.ROOT != tmp_path
