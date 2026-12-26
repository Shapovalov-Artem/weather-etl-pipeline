-- Дневная витрина: одна строка на город и день
INSERT INTO weather_daily
SELECT
    city,
    measured_at::date AS day,
    min(temperature),
    max(temperature),
    sum(precipitation),
    max(wind_speed),
    min(temperature) <= %(frost)s
        OR sum(precipitation) >= %(precipitation)s
        OR max(wind_speed) >= %(wind)s
FROM weather_hourly
GROUP BY city, measured_at::date
ON CONFLICT (city, day) DO UPDATE SET
    min_temperature = EXCLUDED.min_temperature,
    max_temperature = EXCLUDED.max_temperature,
    total_precipitation = EXCLUDED.total_precipitation,
    max_wind_speed = EXCLUDED.max_wind_speed,
    is_risky = EXCLUDED.is_risky;
