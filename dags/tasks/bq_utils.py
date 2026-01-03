import os
from google.cloud import bigquery

def load_gcs_parquet_to_bq(**kwargs):
    """
    Loads every parquet file in a GCS prefix into BigQuery tables.
    Example: gs://bucket/tmp/yellow_tripdata_2025-11.parquet -> dataset.yellow_tripdata_2025_11
    """
    params = kwargs.get("params", {})

    project_id = params.get("project_id") or os.environ.get("GCP_PROJECT_ID")
    dataset_id = params.get("dataset_id", "yellow_taxi")

    bucket_name = os.environ["GCS_BUCKET_NAME"]
    gcs_prefix = params.get("gcs_prefix", "tmp/")  # keep tmp/ if downstream expects it

    client = bigquery.Client(project=project_id)

    # list objects in bucket/prefix
    from google.cloud import storage
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blobs = bucket.list_blobs(prefix=gcs_prefix)

    loaded_any = False

    for blob in blobs:
        if not blob.name.endswith(".parquet"):
            continue

        gcs_uri = f"gs://{bucket_name}/{blob.name}"
        filename = blob.name.split("/")[-1]  # yellow_tripdata_2025-11.parquet

        # table naming: 2025-11 -> 2025_11
        base = filename.replace(".parquet", "").replace("-", "_")
        table_id = f"{project_id}.{dataset_id}.{base}"

        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.PARQUET,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,  # or WRITE_APPEND
        )

        print(f"➡️ Loading {gcs_uri} -> {table_id}")
        load_job = client.load_table_from_uri(gcs_uri, table_id, job_config=job_config)
        load_job.result()  # wait

        loaded_any = True
        print(f"✅ Loaded {gcs_uri} -> {table_id}")

    if not loaded_any:
        print(f"⚠️ No parquet files found under gs://{bucket_name}/{gcs_prefix}")