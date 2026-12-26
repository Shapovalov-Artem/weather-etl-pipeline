from datetime import datetime, timedelta

from airflow.sdk import dag, task


@dag(
    schedule="@hourly",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=2)},
)
def weather_etl():
    @task
    def run_etl():
        from etl.pipeline import run
        run()

    run_etl()


weather_etl()
