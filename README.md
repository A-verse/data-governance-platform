# MovieLens Data Governance & Quality Platform

A portfolio project combining a FastAPI data governance console with a dbt + DuckDB analytics pipeline using the GroupLens MovieLens 20M dataset.

## Features

- Dataset catalog with owner, source system and classification.
- Column-level data dictionary (type, nullability and business description).
- Business glossary and manually recorded dataset-level lineage.
- CSV profiling for missing values, duplicate rows and email validity.
- dbt staging, dimension, fact and mart models in DuckDB.
- dbt model dependency and test-result import from `manifest.json` and `run_results.json`.
- Dashboard summaries for registered datasets, quality runs, dbt models and tests.

> Scope: this is a local learning/portfolio prototype, not a production governance platform. CSV quality score is illustrative. Dataset-level lineage is manually recorded. dbt metadata appears in the dashboard after the sync script is run; it is not a live integration. No Collibra or Snowflake integration is included.

## Dataset

Uses the official [GroupLens MovieLens 20M dataset](https://grouplens.org/datasets/movielens/20m/). It contains 20,000,263 ratings and six CSV files. The dataset is downloaded locally and is not committed to Git.

## Requirements

- Python 3.10+ (tested in the original development environment with Python 3.13)
- PowerShell on Windows or a shell on macOS/Linux
- Internet access for the dataset download

## Setup (Windows PowerShell)

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dbt.txt
python scripts\download_movielens_20m.py
Copy-Item dbt_project\profiles.yml.example dbt_project\profiles.yml
```

The downloader extracts the six CSV files into `dbt_project/seeds/` and keeps the archive in `data/`.

## Run dbt

```powershell
.venv\Scripts\dbt.exe debug --project-dir dbt_project --profiles-dir dbt_project
.venv\Scripts\dbt.exe seed --project-dir dbt_project --profiles-dir dbt_project
.venv\Scripts\dbt.exe build --project-dir dbt_project --profiles-dir dbt_project
```

The DuckDB file is stored at `data/movielens.duckdb`. If you already loaded the CSVs manually into DuckDB, do not rerun `dbt seed` unless you intend to reload the seed tables.

## Run the governance console

Open a second terminal from the repository root:

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. API docs are available at `http://127.0.0.1:8000/docs`. The application stores governance records in `governance.db` (SQLite), separately from the DuckDB analytics warehouse.

## Sync dbt metadata to the dashboard

After `dbt build`, run this from the repository root:

```powershell
.venv\Scripts\python.exe scripts\sync_dbt_artifacts.py
```

The script reads `dbt_project/target/manifest.json` and `run_results.json`, then stores model dependencies and the latest execution results in SQLite. Refresh the dashboard to see the imported model lineage and test results. Run it again after future dbt builds to refresh the snapshot.

## Project structure

```text
app/                  FastAPI, SQLAlchemy models and API
static/               Governance dashboard frontend
scripts/              Dataset downloader and dbt artifact sync
dbt_project/
  models/              Staging, dimensions, facts and marts
  seeds/               Downloaded CSVs (not committed)
  tests/               Singular dbt tests
  dbt_project.yml
  profiles.yml.example
data/                  Local dataset archive and DuckDB (not committed)
requirements.txt
requirements-dbt.txt
```

## Limitations

- MovieLens is historical data, not current streaming/viewership data.
- The CSV profiler loads an uploaded file into Pandas memory; use small samples rather than uploading the full ratings CSV.
- Dataset-level lineage in the governance form is manually entered. dbt model lineage is imported from dbt artifacts by a local sync script.
- The quality score is a simple illustrative penalty score, not a certified enterprise KPI.
- Authentication, role-based permissions, audit logging, production deployment, Collibra and Snowflake integrations are not implemented.

## Author

Made by **Anjali Kamal**
