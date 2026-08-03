CREATE TABLE IF NOT EXISTS basic_calculations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    value_a REAL NOT NULL,
    value_b REAL NOT NULL,
    operation TEXT NOT NULL,
    result REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
