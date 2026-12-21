import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


@pytest.fixture(autouse=True)
def _archive_in_tmp(tmp_path, monkeypatch):
    """Ticks run by tests must not leave screens in the real data/archive folder."""
    from traveldreamer import archive
    monkeypatch.setattr(archive, "ROOT", tmp_path)


@pytest.fixture(autouse=True)
def _ignore_the_real_dotenv(monkeypatch):
    """A machine's own .env (the Pi's has TD_DISPLAY__BACKEND=inky and API keys) must not change test results.
    load_config() reads it by default; tests that want a .env pass an explicit path."""
    from traveldreamer import config
    real = config.load_env
    monkeypatch.setattr(config, "load_env", lambda path=None: real(path) if path else None)
