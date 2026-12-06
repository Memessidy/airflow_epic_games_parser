from datetime import timedelta
import json
import logging
import pendulum
from pathlib import Path
from airflow.sdk import DAG, task
from airflow.providers.standard.operators.bash import BashOperator
from contextlib import closing
from airflow.providers.postgres.hooks.postgres import PostgresHook

with DAG(
        dag_id="epic_free_games",
        start_date=pendulum.datetime(2026, 1, 1, tz="Europe/Kyiv"),
        schedule="0 20 * * 4",
        catchup=False,
        max_active_runs=1,
        tags=["epic-games-parser"],
) as dag:
    parse_games = BashOperator(
        task_id="parse_games",
        bash_command="python -u airflow_export.py",
        cwd="/opt/airflow/dags/epic-games-parser",
        do_xcom_push=True,
        output_processor=json.loads,
        retries=2,
        retry_delay=timedelta(minutes=1),
        execution_timeout=timedelta(minutes=2),
    )


    @task(retries=2, retry_delay=timedelta(minutes=1), execution_timeout=timedelta(minutes=2))
    def save_games(payload: dict) -> int:

        games = payload["current"] + payload["future"]
        if not games:
            logging.info("No games received; database unchanged")
            return 0

        rows = [
            (
                game["epic_id"], game["name"], game["description"], game["url"],
                game["image"], game["start_date"], game["end_date"], game["price"],
            )
            for game in games
        ]
        sql = Path("/opt/airflow/sql/002_insert_games.sql").read_text(encoding="utf-8")

        hook = PostgresHook(postgres_conn_id="games_postgres")
        with closing(hook.get_conn()) as connection:
            try:
                with connection.cursor() as cursor:
                    cursor.executemany(sql, rows)
                connection.commit()
            except Exception:
                connection.rollback()
                raise
        logging.info("Saved %d Epic offers", len(rows))
        return len(rows)


    save_games(parse_games.output)
