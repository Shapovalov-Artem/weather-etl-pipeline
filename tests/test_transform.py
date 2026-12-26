from etl.pipeline import transform

SAMPLE = {
    "hourly": {
        "time": ["2026-12-26T00:00", "2026-12-26T01:00", "2026-12-26T01:00", "2026-12-26T02:00"],
        "temperature_2m": [-5.0, -6.0, -6.0, None],
        "precipitation": [0.0, 0.2, 0.2, 0.0],
        "wind_speed_10m": [10.0, 12.0, 12.0, 11.0],
    }
}


def test_removes_duplicates_and_empty_values():
    df = transform(SAMPLE, "Москва")
    assert len(df) == 2


def test_columns_and_types():
    df = transform(SAMPLE, "Москва")
    assert list(df.columns) == ["city", "measured_at", "temperature", "precipitation", "wind_speed"]
    assert df["measured_at"].dt.hour.tolist() == [0, 1]
