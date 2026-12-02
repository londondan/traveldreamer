CREATE TABLE destination (
    code TEXT PRIMARY KEY,            -- airport code
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    region TEXT,
    lat REAL, lon REAL
);
CREATE TABLE destination_content (
    code TEXT PRIMARY KEY REFERENCES destination(code),
    known_for TEXT NOT NULL,          -- JSON list of 3 {text, icon}
    reviewed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE travel_window (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL, start_date TEXT NOT NULL, end_date TEXT NOT NULL,
    UNIQUE (start_date, end_date)
);
CREATE TABLE fare_quote (
    id INTEGER PRIMARY KEY,
    destination_code TEXT NOT NULL,
    window_id INTEGER REFERENCES travel_window(id),
    price INTEGER NOT NULL,
    outbound_date TEXT, return_date TEXT,
    stops INTEGER, duration_min INTEGER, airline TEXT,
    search_url TEXT,
    fetched_at TEXT NOT NULL,
    raw_json TEXT                     -- pruned after 30 days
);
CREATE INDEX fare_quote_dest_window ON fare_quote(destination_code, window_id, fetched_at);
CREATE TABLE daily_pick (
    day TEXT NOT NULL,
    slot INTEGER NOT NULL CHECK (slot IN (1,2,3)),
    destination_code TEXT NOT NULL,
    PRIMARY KEY (day, slot)
);
CREATE TABLE api_usage (
    id INTEGER PRIMARY KEY,
    month TEXT NOT NULL,              -- YYYY-MM
    at TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    ok INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX api_usage_month ON api_usage(month);
