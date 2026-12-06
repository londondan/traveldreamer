CREATE TABLE price_insight (           -- V1 W3: Google's own price history for one route and window
    code TEXT NOT NULL,                -- destination airport code
    window_id INTEGER NOT NULL REFERENCES travel_window(id),
    day TEXT NOT NULL,                 -- local day fetched; one row per route, window and day
    fetched_at TEXT NOT NULL,
    price_level TEXT,                  -- Google's label: low, typical or high
    typical_low INTEGER, typical_high INTEGER,
    lowest_price INTEGER NOT NULL,     -- the route's price on the day, from the same call as the history
    history TEXT NOT NULL,             -- JSON [[YYYY-MM-DD, price], ...], oldest first
    PRIMARY KEY (code, window_id, day)
);
