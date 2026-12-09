import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


@pytest.fixture(autouse=True)
def _archive_in_tmp(tmp_path, monkeypatch):
    """Ticks run by tests must not leave screens in the real data/archive folder."""
    from traveldreamer import archive
    monkeypatch.setattr(archive, "ROOT", tmp_path)
