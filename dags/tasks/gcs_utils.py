import os
from google.cloud import storage

DATA_DIR = "/opt/airflow/data"

def load_to_gcs(**kwargs):
    bucket_name = os.environ["GCS_BUCKET_NAME"]
    client = storage.Client()
    bucket = client.bucket(bucket_name)

    prefix = "tmp/"   # change to "raw/" if you prefer
    timeout_s = 1200  # 20 minutes

    for fname in os.listdir(DATA_DIR):
        if not fname.endswith(".parquet"):
            continue

        local_path = os.path.join(DATA_DIR, fname)
        blob = bucket.blob(f"{prefix}{fname}")

        # 1) smaller chunks so a single slow write doesn’t kill the whole upload
        blob.chunk_size = 4 * 1024 * 1024  # 8MB (you can try 4MB if it still times out)

        # 2) give the upload enough time
        blob.upload_from_filename(local_path, timeout=timeout_s)

        print(f"✅ Uploaded {local_path} -> gs://{bucket_name}/{prefix}{fname}")