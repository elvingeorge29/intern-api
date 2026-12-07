CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS daily_weather (
    location_name TEXT NOT NULL,
    date DATE NOT NULL,
    temperature_2m_max REAL,
    temperature_2m_min REAL,
    precipitation_mm REAL,
    last_written TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (location_name, date)
);

CREATE TABLE IF NOT EXISTS commodity_prices (
    series_id TEXT NOT NULL,
    date DATE NOT NULL,
    value DOUBLE PRECISION,
    last_written TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (series_id, date)
);