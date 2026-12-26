CREATE TABLE IF NOT EXISTS weather_hourly (
    city          text      NOT NULL,
    measured_at   timestamp NOT NULL,   -- московское время
    temperature   real      NOT NULL,   -- °C
    precipitation real      NOT NULL,   -- мм
    wind_speed    real      NOT NULL,   -- км/ч
    loaded_at     timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (city, measured_at)
);

CREATE TABLE IF NOT EXISTS weather_daily (
    city                text    NOT NULL,
    day                 date    NOT NULL,
    min_temperature     real    NOT NULL,
    max_temperature     real    NOT NULL,
    total_precipitation real    NOT NULL,
    max_wind_speed      real    NOT NULL,
    is_risky            boolean NOT NULL,
    PRIMARY KEY (city, day)
);
