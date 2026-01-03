from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

DBT_PROJECT_DIR = "/opt/airflow/dbt/taxi_analytics"

with DAG(
    dag_id="dbt_taxi_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule=None,  # manual for now
    catchup=False,
    tags=["dbt", "taxi"],
) as dag:

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"""
        cd {DBT_PROJECT_DIR} &&
        dbt run --select +fact_trips
        """,
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"""
        cd {DBT_PROJECT_DIR} &&
        dbt test --select fact_trips
        """,
    )

    dbt_run >> dbt_test