import os
from pathlib import Path

import pandas as pd
import psycopg2
import requests
from psycopg2.extras import execute_values

from etl.config import API_URL, CITIES, FROST_C, PRECIPITATION_MM, WIND_KMH

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"

COLUMNS = {
    "time": "measured_at",
    "temperature_2m": "temperature",
    "precipitation": "precipitation",
    "wind_speed_10m": "wind_speed",
}


def extract(latitude: float, longitude: float) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,precipitation,wind_speed_10m",
        "past_days": 7,
        "forecast_days": 3,
        "timezone": "Europe/Moscow",
    }
    response = requests.get(API_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def transform(data: dict, city: str) -> pd.DataFrame:
    df = pd.DataFrame(data["hourly"])[list(COLUMNS)].rename(columns=COLUMNS)
    df["measured_at"] = pd.to_datetime(df["measured_at"])
    # Пустые строки без измерений нам не нужны, дубли по времени тоже
    df = df.dropna().drop_duplicates(subset="measured_at")
    df.insert(0, "city", city)
    return df


def connect():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "weather"),
        user=os.getenv("DB_USER", "weather"),
        password=os.environ["DB_PASSWORD"],
    )


def run_sql_file(cursor, name: str, params: dict | None = None):
    cursor.execute((SQL_DIR / name).read_text(encoding="utf-8"), params)    


def load(df: pd.DataFrame, connection):
    rows = [
        (r.city, r.measured_at.to_pydatetime(), float(r.temperature),
         float(r.precipitation), float(r.wind_speed))
        for r in df.itertuples(index=False)
    ]
    # ON CONFLICT: повторный запуск обновляет строки, а не создаёт дубли
    query = """
        INSERT INTO weather_hourly (city, measured_at, temperature, precipitation, wind_speed)
        VALUES %s
        ON CONFLICT (city, measured_at) DO UPDATE SET
            temperature = EXCLUDED.temperature,
            precipitation = EXCLUDED.precipitation,
            wind_speed = EXCLUDED.wind_speed,
            loaded_at = now()
    """
    with connection.cursor() as cursor:
        execute_values(cursor, query, rows)


def build_mart(connection):
    with connection.cursor() as cursor:
        run_sql_file(cursor, "mart.sql", {
            "frost": FROST_C,
            "precipitation": PRECIPITATION_MM,
            "wind": WIND_KMH,
        })


def run():
    frames = [
        transform(extract(c["latitude"], c["longitude"]), c["name"])
        for c in CITIES
    ]
    df = pd.concat(frames, ignore_index=True)

    connection = connect()
    try:
        with connection:  # одна транзакция: либо всё, либо ничего
            with connection.cursor() as cursor:
                run_sql_file(cursor, "schema.sql")
            load(df, connection)
            build_mart(connection)
    finally:
        connection.close()
    print(f"Загружено строк: {len(df)}")


if __name__ == "__main__":
    run()
