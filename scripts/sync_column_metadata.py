"""Idempotently sync selected DuckDB dbt model columns into the governance catalog.

Run from any directory with:
    .venv\\Scripts\\python.exe scripts\\sync_column_metadata.py

The script documents columns using qualified names (model_name.column_name),
so repeated column names from different dbt models remain distinguishable.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# The application's default SQLite URL is relative to the working directory.
# Anchor it to the project root so this script can be launched from anywhere.
import os
os.chdir(ROOT)

import duckdb
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Dataset, DatasetColumn

DUCKDB_PATH = ROOT / "data" / "movielens.duckdb"

# These are the exact models whose schemas were inspected in DuckDB.
# They are documented under the registered analytics dataset, with qualified
# column names preserving the originating dbt model.
MODEL_DESCRIPTIONS = {
    "mart_movie_performance": {
        "movie_id": "Unique identifier of a movie.",
        "movie_title": "Title of the movie.",
        "genres": "Genres associated with the movie.",
        "rating_count": "Total number of ratings received by the movie.",
        "average_rating": "Average user rating for the movie.",
        "unique_raters": "Number of distinct users who rated the movie.",
    },
    "mart_genre_performance": {
        "genre": "Movie genre used to aggregate rating metrics.",
        "rating_count": "Total number of ratings associated with the genre.",
        "average_rating": "Average rating across movies in the genre.",
    },
    "dim_movies": {
        "movie_id": "Unique movie identifier.",
        "movie_title": "Movie title.",
        "genres": "Original genre information for the movie.",
        "genre_array": "Genre values represented as an array.",
        "imdb_id": "IMDb identifier associated with the movie.",
        "tmdb_id": "TMDb identifier associated with the movie.",
    },
}

DATASET_NAME = "Movie Performance Mart"


def main() -> int:
    if not DUCKDB_PATH.exists():
        print(f"ERROR: DuckDB database not found: {DUCKDB_PATH}")
        return 1

    with SessionLocal() as session:
        dataset = session.scalar(
            select(Dataset).where(Dataset.name == DATASET_NAME)
        )
        if dataset is None:
            print(f"ERROR: Registered dataset '{DATASET_NAME}' was not found in governance.db.")
            print("Register it in the dashboard first, then rerun this script.")
            return 1

        con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
        inserted = 0
        updated = 0
        unchanged = 0

        try:
            for model_name, descriptions in MODEL_DESCRIPTIONS.items():
                # DESCRIBE returns: column name, type, nullability, ...
                schema_rows = con.execute(
                    f'DESCRIBE "main"."{model_name}"'
                ).fetchall()

                for row in schema_rows:
                    column_name, data_type, nullability = row[0], row[1], row[2]
                    qualified_name = f"{model_name}.{column_name}"
                    description = descriptions.get(
                        column_name,
                        f"Column {column_name} from dbt model {model_name}.",
                    )
                    nullable = str(nullability).upper() == "YES"

                    existing = session.scalar(
                        select(DatasetColumn).where(
                            DatasetColumn.dataset_id == dataset.id,
                            DatasetColumn.name == qualified_name,
                        )
                    )

                    if existing is None:
                        session.add(
                            DatasetColumn(
                                dataset_id=dataset.id,
                                name=qualified_name,
                                data_type=str(data_type),
                                description=description,
                                nullable=nullable,
                            )
                        )
                        inserted += 1
                    else:
                        changed = (
                            existing.data_type != str(data_type)
                            or existing.description != description
                            or existing.nullable != nullable
                        )
                        if changed:
                            existing.data_type = str(data_type)
                            existing.description = description
                            existing.nullable = nullable
                            updated += 1
                        else:
                            unchanged += 1

            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            con.close()

    print("Column metadata sync completed.")
    print(f"Dataset: {DATASET_NAME}")
    print(f"Inserted: {inserted}")
    print(f"Updated: {updated}")
    print(f"Unchanged: {unchanged}")
    print(f"Total documented columns: {inserted + updated + unchanged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
