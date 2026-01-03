import os
import requests
from datetime import datetime
from dateutil.relativedelta import relativedelta

DATA_DIR = "/opt/airflow/data"

def download_file(url):
    """Download a single file from a URL into the data directory."""
    file_name = url.split("/")[-1]
    file_path = os.path.join(DATA_DIR, file_name)

    response = requests.get(url)
    response.raise_for_status()

    with open(file_path, "wb") as f:
        f.write(response.content)
    print(f"✅ Downloaded {url} to {file_path}")


def download_from_prefix(base_url: str, start_year: int, start_month: int, end_year: int, end_month: int, suffix=".csv"):
    """Download multiple files based on a URL prefix and date range."""
    cur = datetime(start_year, start_month, 1)
    end = datetime(end_year, end_month, 1)
    
    while cur <= end:
        formatted = cur.strftime("%Y-%m")
        full_url = f"{base_url}{formatted}{suffix}"
        try:
            download_file(full_url)
        except Exception as e:
            print(f"⚠️ Failed to download {full_url}: {e}")
        cur += relativedelta(months=1)


def validate_and_download(**kwargs):
    """Validate parameters and decide whether to run prefix-based or individual file downloads."""
    params = kwargs.get("params", {})
    base_url = params.get("base_url")
    urls = params.get("urls", [])
    start_year = params.get("start_year")
    start_month = params.get("start_month")
    end_year = params.get("end_year")
    end_month = params.get("end_month")
    suffix = params.get("suffix", ".parquet")

    if not base_url and not urls:
        raise ValueError("❌ No download parameters provided. Specify either 'base_url' for prefix mode or 'urls' for single file mode.")

    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

    if base_url:
        required = [start_year, start_month, end_year, end_month]
        if any(v is None for v in required):
            raise ValueError("❌ Missing date parameters for prefix download (need start_year, start_month, end_year, end_month).")

        download_from_prefix(
            base_url=base_url,
            start_year=start_year,
            start_month=start_month,
            end_year=end_year,
            end_month=end_month,
            suffix=suffix
        )

    elif urls:
        for url in urls:
            try:
                download_file(url)
            except Exception as e:
                print(f"⚠️ Failed to download {url}: {e}")