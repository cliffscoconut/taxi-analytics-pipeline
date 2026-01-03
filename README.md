## Pipeline Overview

1. **Ingest**
   - Download monthly taxi parquet files inside Airflow
   - Stored locally in the container at `/opt/airflow/data` (mounted to `./data` on your Mac)

2. **Raw storage (GCS)**
   - Upload parquet files to GCS
   - Location: `gs://ny-taxi-bucket-1015/tmp/` (or whatever prefix you choose)

3. **Warehouse load (BigQuery)**
   - Load parquet files from GCS into BigQuery
   - Dataset: `yellow_taxi`
   - One table per file (example: `yellow_tripdata_2025_11`)

4. **Transform (dbt)**
   - dbt staging models clean and standardize raw tables
   - fact models aggregate trips and revenue (example: `fact_trips`)

5. **Serve**
   - Looker Studio reads from the dbt output tables

   ## Idempotency and data quality notes

### Idempotency (safe to rerun)
This pipeline is designed to be safe to rerun without duplicating results:

- **GCS upload:** objects are written to a deterministic path (same filename), so reruns overwrite the same object.
- **BigQuery load:** uses `WRITE_TRUNCATE` per table, so reruns replace the table contents rather than append duplicates.
- **dbt models:** models are built deterministically from upstream sources, so reruns rebuild the same outputs given the same inputs.

### Data quality (month boundary reality check)
NYC Taxi “monthly” files can include trips whose pickup timestamps fall slightly outside the calendar month (end-of-month and beginning-of-next-month spillover). This is expected in some public datasets and can cause date-dimension relationship tests to fail if the date table does not cover those extra dates.

Recommended handling (current stance)
- Do not drop “out-of-month” rows unless you’ve verified they also exist in the neighboring month’s file.
- Prefer widening the date dimension to cover the full min/max dates present in the raw tables.
- If you need month-specific reporting, filter at the reporting layer (e.g., where pickup_datetime is within the month), rather than deleting rows from raw.