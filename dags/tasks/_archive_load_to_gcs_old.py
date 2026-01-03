import os
from google.cloud import storage

def load_to_gcs():
    # Get bucket name from environment variable
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    client = storage.Client()
    bucket = client.bucket(bucket_name)

    local_data_dir = "data/"  # adjust if your data folder is elsewhere
    gcs_prefix = "tmp/"  # destination folder in your GCS bucket

    # Loop through all files in the data directory
    for filename in os.listdir(local_data_dir):
        local_path = os.path.join(local_data_dir, filename)

        # Skip directories
        if not os.path.isfile(local_path):
            continue

        # Define GCS destination path
        blob_path = os.path.join(gcs_prefix, filename)

        # Upload file
        blob = bucket.blob(blob_path)
        blob.upload_from_filename(local_path)
        print(f"✅ Uploaded {filename} → gs://{bucket_name}/{blob_path}")