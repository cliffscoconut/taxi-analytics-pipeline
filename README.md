# Taxi Analytics (dbt + BigQuery)

## Project Overview

This project demonstrates an end-to-end **analytics engineering** workflow using **dbt** and **BigQuery**.

Raw NYC Yellow Taxi trip data is transformed into clean, well-documented analytics models suitable for reporting and BI tools. The emphasis is on **analytics best practices**, not ingestion at scale.

This repository serves as a **reference analytics pipeline** that can be adapted to other transactional datasets.

---

## What this project demonstrates

- Modeling raw transactional data into analytics-ready tables
- Defining and enforcing data quality with dbt tests
- Explicit handling of data grain and aggregation
- Structuring analytics projects for clarity and extensibility
- Designing pipelines that are safe to rerun (idempotent)

---

## Data Source

- **Dataset:** NYC Yellow Taxi trips
- **Format:** Parquet
- **Storage:** Google Cloud Storage (GCS)
- **Warehouse:** BigQuery
- **Granularity:**
  - Raw layer: individual taxi trips
  - Analytics layer: daily aggregates

To keep scope focused while preserving realism, this project uses a single monthly partition (January 2024).

---

## Architecture

The data flow follows a standard modern analytics stack:

GCS (raw parquet)
↓
BigQuery (raw source tables)
↓
dbt staging models (cleaned views)
↓
dbt mart models (analytics tables)
↓
BI / reporting tools

---

## Pipeline Overview

1. **Ingest**
   - Monthly taxi parquet files are downloaded inside Airflow
   - Files are stored locally in the container at `/opt/airflow/data`
   - This path is mounted to `./data` on the host machine

2. **Raw storage (GCS)**
   - Parquet files are uploaded to Google Cloud Storage
   - Location: `gs://<bucket-name>/tmp/`
   - Objects are written using deterministic filenames

3. **Warehouse load (BigQuery)**
   - Parquet files are loaded from GCS into BigQuery
   - Dataset: `yellow_taxi`
   - One table per file (example: `yellow_tripdata_2024_01`)
   - Loads use `WRITE_TRUNCATE` to avoid duplicate data

4. **Transform (dbt)**
   - Staging models standardize raw fields and timestamps
   - Fact models aggregate trips and revenue at a daily grain
   - Example analytics model: `fact_trips`

5. **Serve**
   - Analytics tables are consumable by BI tools such as Looker Studio

---

## Idempotency and data quality notes

### Idempotency (safe to rerun)

This pipeline is designed to be safe to rerun without duplicating results:

- **GCS uploads:** objects are written to deterministic paths and overwritten on rerun
- **BigQuery loads:** tables are replaced using `WRITE_TRUNCATE`
- **dbt models:** outputs are fully rebuilt from upstream sources

Given the same inputs, rerunning the pipeline produces the same outputs.

### Data quality and month-boundary behavior

NYC Taxi “monthly” files may include trips whose pickup timestamps fall slightly outside the calendar month (end-of-month or beginning-of-next-month spillover). This behavior is expected in some public datasets.

To handle this correctly:

- Raw data is preserved as-is
- Date dimensions should cover the full min/max date range present in the data
- Month-specific filtering should occur at the reporting layer, not by deleting raw rows

---

## Extensibility

This project is intentionally structured to be reusable.

The same patterns demonstrated here can be applied to other transactional datasets, including proprietary business data such as rentals, bookings, or orders. Only the source schema and business logic need to change; the overall architecture remains the same.
