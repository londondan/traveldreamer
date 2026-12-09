CREATE TABLE alert_sent (              -- V1 W4: one row per push notice sent, so each is sent once
    key TEXT PRIMARY KEY,              -- e.g. 'stale:36:<last fetch time>' or 'quota:0.9:2027-01'
    sent_at TEXT NOT NULL
);
