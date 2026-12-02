ALTER TABLE fare_quote ADD COLUMN region TEXT;
CREATE TABLE raw_response (            -- D5: raw JSON kept 30 days, then pruned
    id INTEGER PRIMARY KEY,
    fetched_at TEXT NOT NULL,
    region TEXT NOT NULL,
    body TEXT NOT NULL
);
CREATE INDEX raw_response_at ON raw_response(fetched_at);
