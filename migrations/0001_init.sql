CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    age INTEGER,
    gender TEXT,
    hypertension TEXT,
    heart_disease TEXT,
    diabetes TEXT,
    glucose REAL,
    bmi REAL,
    probability REAL,
    risk_category TEXT,
    created_at TEXT
);
