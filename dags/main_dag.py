from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

from tasks.download_utils import validate_and_download
from tasks.gcs_utils import load_to_gcs
from tasks.bq_utils import load_gcs_parquet_to_bq

with DAG(
    dag_id="ny_taxi_ingest_to_bq",
    start_date=datetime(2025, 12, 1),
    schedule=None,
    catchup=False,
    default_args={"retries": 1},
) as dag:

    download = PythonOperator(
        task_id="download",
        python_callable=validate_and_download,
        params={
            "base_url": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_",
            "start_year": 2025,
            "start_month": 11,
            "end_year": 2025,
            "end_month": 11,
            "suffix": ".parquet",
        },
    )

    upload_gcs = PythonOperator(
        task_id="upload_to_gcs",
        python_callable=load_to_gcs,
    )

    load_bq = PythonOperator(
        task_id="load_to_bigquery",
        python_callable=load_gcs_parquet_to_bq,
        params={
            "project_id": "thisisatest-1015",   # or set GCP_PROJECT_ID env var
            "dataset_id": "yellow_taxi",
            "gcs_prefix": "tmp/",
        },
    )

    download >> upload_gcs >> load_bq