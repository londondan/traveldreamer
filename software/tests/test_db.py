from traveldreamer.db import connect, migrate


def test_tables_exist():
    names = {r[0] for r in connect().execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"destination", "destination_content", "fare_quote", "daily_pick",
            "api_usage", "travel_window"} <= names


def test_migrate_is_idempotent():
    c = connect()
    assert migrate(c) == []
