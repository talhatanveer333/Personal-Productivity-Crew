CREATE TABLE IF NOT EXISTS screenshots (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    filepath   TEXT    NOT NULL,
    timestamp  TEXT    NOT NULL,
    analysis   TEXT,                                    -- JSON string from vision model
    created_at TEXT    DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    app_name         TEXT    NOT NULL,
    window_title     TEXT,
    timestamp        TEXT    NOT NULL,
    duration_seconds INTEGER DEFAULT 60
);

CREATE TABLE IF NOT EXISTS idle_periods (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    start_time       TEXT    NOT NULL,
    end_time         TEXT,
    duration_seconds INTEGER
);

CREATE TABLE IF NOT EXISTS mood_logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    energy_level INTEGER NOT NULL CHECK(energy_level BETWEEN 1 AND 5),
    timestamp    TEXT    NOT NULL
);

-- Indexes for date-range queries used by crew tools
CREATE INDEX IF NOT EXISTS idx_screenshots_timestamp   ON screenshots(timestamp);
CREATE INDEX IF NOT EXISTS idx_activity_timestamp      ON activity_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_idle_start_time         ON idle_periods(start_time);
CREATE INDEX IF NOT EXISTS idx_mood_timestamp          ON mood_logs(timestamp);
