# 📊 MovieLens Data Governance & Quality Platform

\<p align="justify">
&#x20; An end-to-end data governance and quality platform built around the MovieLens 20M dataset. The project brings together dataset cataloguing, column-level metadata management, business glossary, data lineage, automated data profiling, and dbt transformation monitoring in a unified governance console.

Built using FastAPI, Python, SQLite, DuckDB, and dbt Core, the platform demonstrates how data teams can document datasets, understand their structure, monitor data quality, track transformation dependencies, and maintain consistent business definitions across an analytics workflow.

\</p>

\<p align="center">
&#x20; \<img src="[https://skillicons.dev/icons?i=python,fastapi,sqlite,postgres,git,docker](https://skillicons.dev/icons?i=python,fastapi,sqlite,postgres,git,docker)" />
&#x20; \<br>\<br>
&#x20; \<img src="[https://img.shields.io/badge/DuckDB-Analytics-yellow?style=flat-square](https://img.shields.io/badge/DuckDB-Analytics-yellow?style=flat-square)" />
&#x20; \<img src="[https://img.shields.io/badge/dbt-Transformations-orange?style=flat-square](https://img.shields.io/badge/dbt-Transformations-orange?style=flat-square)" />
&#x20; \<img src="[https://img.shields.io/badge/Pandas-Data%20Profiling-blue?style=flat-square](https://img.shields.io/badge/Pandas-Data%20Profiling-blue?style=flat-square)" />
\</p>

---

### ✨ At a Glance

\<table width="100%" border="0">
\<tr>
\<td align="center" width="20%">
\<b>📚 Data Catalog\</b>\<br>
\<sub>Dataset registration · Ownership\</sub>
\</td>
\<td align="center" width="20%">
\<b>🧾 Data Dictionary\</b>\<br>
\<sub>Column metadata · Schema\</sub>
\</td>
\<td align="center" width="20%">
\<b>📖 Business Glossary\</b>\<br>
\<sub>Definitions · Stewardship\</sub>
\</td>
\<td align="center" width="20%">
\<b>🔍 Data Quality\</b>\<br>
\<sub>Profiling · Quality scores\</sub>
\</td>
\<td align="center" width="20%">
\<b>🔗 Data Lineage\</b>\<br>
\<sub>Dependencies · dbt models\</sub>
\</td>
\</tr>
\</table>

---

### 🖥️ Dashboard Preview

\<p align="center">
&#x20; \<img src="screenshots/dashboard.png" width="100%" alt="Governance Dashboard" />
\</p>

The governance dashboard provides a consolidated view of registered datasets, recent quality runs, documented metadata, and transformation information.

---

### 🏗️ Architecture

```text
                   MovieLens 20M Dataset
                            │
                            ▼
                     Raw CSV Files
                            │
                            ▼
                       DuckDB
                    Analytics Storage
                            │
                            ▼
                      dbt Core
                ┌───────────┼───────────┐
                │           │           │
             Staging    Dimensions     Facts
                │           │           │
                └───────────┼───────────┘
                            │
                            ▼
                     Analytics Marts
                            │
                            ▼
                    Governance Console
                            │
                 ┌──────────┼──────────┐
                 │          │          │
             Data Catalog  Data Quality  Lineage
                 │          │          │
                 └──────────┼──────────┘
                            │
                            ▼
                       FastAPI
                            │
                            ▼
                    HTML Dashboard

                 SQLite Governance Metadata
```

The architecture separates analytical data storage from governance metadata:

- **DuckDB:** Stores MovieLens data and transformed analytical models.
- **dbt Core:** Handles SQL-based transformations, model dependencies, and tests.
- **SQLite:** Stores governance metadata such as datasets, glossary terms, column definitions, and lineage records.
- **FastAPI:** Exposes backend APIs and serves the governance dashboard.

---

### 📚 Data Catalog

The data catalog provides a central place to register and describe datasets.

#### Core Features

- Dataset registration and discovery.
- Dataset source and ownership information.
- Data classification.
- Dataset-level metadata management.
- Centralized visibility into registered datasets.

\<p align="center">
&#x20; \<img src="screenshots/data-catalog.png" width="100%" alt="Data Catalog and Recent Quality Runs" />
\</p>

---

### 🧾 Column-Level Data Dictionary

The data dictionary documents the structure and meaning of individual dataset columns.

#### Metadata Captured

- Column name.
- Data type.
- Business description.
- Nullability.
- Associated dataset.

The implementation supports documenting column-level metadata and synchronizing metadata for dbt models through a dedicated script.

The project currently includes **15 documented columns**.

\<p align="center">
&#x20; \<img src="screenshots/dictionary.png" width="100%" alt="Column-Level Data Dictionary and dbt Model Lineage" />
\</p>

---

### 📖 Business Glossary

The business glossary establishes shared definitions for important business and analytical terms.

#### Core Features

- Create business terms.
- Add standardized business definitions.
- Assign business domains.
- Identify responsible data stewards.
- Maintain consistent terminology across datasets.

Example:

| Term           | Definition                                                          | Domain          |
| -------------- | ------------------------------------------------------------------- | --------------- |
| Average Rating | Average user rating assigned to a movie based on submitted ratings. | Movie Analytics |

---

### 🔗 Data Lineage

Data lineage helps explain how data moves from a source dataset to a transformed target dataset.

#### Dataset-Level Lineage

The platform supports recording relationships between registered datasets, including the transformation involved.

Example:

```text
MovieLens 20M
      │
      ▼
dbt: stg_movies
      │
      ▼
dim_movies
      │
      ▼
mart_movie_performance
      │
      ▼
Movie Performance Mart
```

#### dbt Model Lineage

The platform also imports dbt model dependencies from `manifest.json`.

This provides visibility into:

- dbt model names.
- Model schemas.
- Upstream dependencies.
- Transformation relationships.

\<p align="center">
&#x20; \<img src="screenshots/Data%20Lineage.png" width="100%" alt="Business Glossary and Dataset-Level Data Lineage" />
\</p>

---

### 🔍 Data Quality & Profiling

The platform includes a CSV profiling workflow to inspect datasets and identify common data quality issues.

#### Quality Checks

- Missing value detection.
- Duplicate row detection.
- Email format validation.
- Quality score calculation.
- Quality issue reporting.
- Recent quality run tracking.

The dashboard displays quality results, including the dataset, profiled file, score, and number of detected issues.

**Note:** The quality score is an illustrative metric for this starter implementation, not a certified business KPI.

---

### ⚙️ Data Transformation with dbt

The analytics layer uses dbt Core with the DuckDB adapter to transform raw MovieLens data into structured analytical models.

#### Transformation Layers

```text
Raw MovieLens Tables
         │
         ▼
    Staging Models
         │
         ▼
  Dimensions & Facts
         │
         ▼
   Analytics Marts
```

#### Implemented Models

- Staging models for raw datasets.
- Dimension models for movies and users.
- Fact models for ratings and genome scores.
- Genre performance mart.
- Movie performance mart.

#### dbt Metadata Integration

The project imports dbt metadata from:

- `manifest.json` for model dependencies.
- `run_results.json` for execution and test results.

A dedicated synchronization script makes this metadata available in the governance console.

#### Validation Results

| Metric       | Result |
| ------------ | -----: |
| dbt Models   |     13 |
| dbt Tests    |     28 |
| Passed Tests |     28 |
| Failed Tests |      0 |

These results reflect the completed local project run.

---

### 🗄️ Data Architecture

The project uses two separate storage layers for analytical data and governance information.

#### Analytics Storage: DuckDB

The MovieLens dataset is stored in DuckDB.

| Source Table  |       Rows |
| ------------- | ---------: |
| movies        |     27,278 |
| ratings       | 20,000,263 |
| tags          |    465,564 |
| links         |     27,278 |
| genome_scores | 11,709,768 |
| genome_tags   |      1,128 |

#### Governance Storage: SQLite

SQLite stores application metadata, including:

- Registered datasets.
- Column-level metadata.
- Business glossary terms.
- Dataset lineage relationships.
- Data quality run information.
- Imported dbt metadata.

This separation keeps analytical workloads independent of governance metadata management.

---

### 🛠️ Technology Stack

| Category            | Technologies          |
| ------------------- | --------------------- |
| Language            | Python, SQL           |
| Backend             | FastAPI               |
| Frontend            | HTML, CSS, JavaScript |
| Analytics Database  | DuckDB                |
| Governance Database | SQLite                |
| Data Processing     | Pandas                |
| Transformation      | dbt Core, dbt-duckdb  |
| APIs                | REST APIs             |
| Development Tools   | Git, GitHub, Docker   |

---

### 🚀 Getting Started

#### Prerequisites

- Python 3.11 or later.
- Git.
- MovieLens 20M dataset.
- dbt Core and dbt-duckdb.

#### 1. Clone the Repository

```bash
git clone https://github.com/A-verse/data-governance-platform.git

cd data-governance-platform
```

#### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
py -m venv .venv

.\.venv\Scripts\Activate.ps1
```

#### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

Install dbt and the DuckDB adapter:

```powershell
pip install dbt-core==1.9.0 dbt-duckdb==1.9.0
```

#### 4. Configure dbt

Create your local dbt profile using the provided example:

```powershell
Copy-Item dbt_project/profiles.yml.example dbt_project/profiles.yml
```

Ensure the profile points to your local DuckDB database at the configured path.

#### 5. Prepare the Dataset

Download the MovieLens 20M dataset from GroupLens:

[https://grouplens.org/datasets/movielens/20m/](https://grouplens.org/datasets/movielens/20m/)

Prepare the raw MovieLens tables in the DuckDB database at the path configured in your dbt profile.

The local dataset and DuckDB database are not included in this repository because of their size.

#### 6. Run dbt Transformations

```powershell
.\.venv\Scripts\dbt.exe run --project-dir dbt_project --profiles-dir dbt_project
```

Run dbt tests:

```powershell
.\.venv\Scripts\dbt.exe test --project-dir dbt_project --profiles-dir dbt_project
```

#### 7. Start the Governance Console

From the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

#### 8. Synchronize dbt Metadata

After running dbt, synchronize model and test metadata with the governance console using the project script:

```powershell
.\.venv\Scripts\python.exe scripts/sync_column_metadata.py
```

---

### 📁 Project Structure

```text
data-governance-platform/
│
├── app/
│   ├── main.py
│   ├── database.py
│   └── ...
│
├── static/
│   └── index.html
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   ├── dimensions/
│   │   ├── facts/
│   │   └── marts/
│   ├── seeds/
│   ├── dbt_project.yml
│   └── profiles.yml.example
│
├── scripts/
│   └── sync_column_metadata.py
│
├── screenshots/
│   ├── dashboard.png
│   ├── data-catalog.png
│   ├── dictionary.png
│   └── Data Lineage.png
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

### ⚠️ Scope & Current Limitations

This project is a starter implementation intended to demonstrate core data governance and quality workflows.

- Dataset-level lineage is manually recorded through the governance console.
- dbt metadata is imported through a local synchronization script rather than a live integration.
- The quality score is illustrative and is not a certified enterprise KPI.
- The MovieLens dataset contains historical ratings data, with records through March 2015.
- Production-grade authentication, advanced permissions, enterprise stewardship workflows, and audit logging are outside the current scope.
- The full MovieLens dataset and local DuckDB database are not committed to the repository.

---

### 🎯 Project Objective

The objective of this project is to demonstrate how data governance concepts can be translated into a working software platform by combining:

- Metadata management.
- Data discovery and documentation.
- Business glossary management.
- Data quality profiling.
- Dataset and model lineage.
- SQL transformation workflows.
- dbt metadata integration.

It provides a practical foundation for understanding data governance workflows and the relationship between analytics engineering and data management.

---

\<p align="center"> &#x20;

⭐ \<b>If you find this project useful, consider starring the repository!\</b> &#x20;

\<br>\<br> &#x20;

Built by \<b>Anjali Kamal\</b>&#x20;

&#x20; \</p>
