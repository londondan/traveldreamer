CREATE TABLE weather_reading (         -- D6: last current temperature per place
    code TEXT PRIMARY KEY,             -- airport code
    fetched_at TEXT NOT NULL,
    temp_f INTEGER NOT NULL
);
