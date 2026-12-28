"""Sync dbt manifest.json and run_results.json into the governance SQLite database.
Run dbt build first, then execute this script from the repository root.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import select
from app.database import Base, engine, SessionLocal
from app.models import DbtModel, DbtTestResult

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "dbt_project" / "target"
MANIFEST = TARGET / "manifest.json"
RUN_RESULTS = TARGET / "run_results.json"


def main():
    if not MANIFEST.exists() or not RUN_RESULTS.exists():
        raise SystemExit("dbt artifacts not found. Run dbt build --project-dir dbt_project --profiles-dir dbt_project first.")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results = json.loads(RUN_RESULTS.read_text(encoding="utf-8"))
    Base.metadata.create_all(bind=engine)
    now = datetime.now(timezone.utc)
    nodes = manifest.get("nodes", {})
    models = [n for n in nodes.values() if n.get("resource_type") == "model"]
    with SessionLocal() as db:
        current_ids = set()
        for node in models:
            uid = node["unique_id"]
            current_ids.add(uid)
            row = db.scalar(select(DbtModel).where(DbtModel.unique_id == uid))
            if row is None:
                row = DbtModel(unique_id=uid, name=node.get("name", uid), schema_name=node.get("schema", ""), database_name=node.get("database", ""), description=node.get("description", ""), path=node.get("original_file_path", ""), depends_on_json="[]")
                db.add(row)
            row.name = node.get("name", uid)
            row.schema_name = node.get("schema", "") or ""
            row.database_name = node.get("database", "") or ""
            row.description = node.get("description", "") or ""
            row.path = node.get("original_file_path", "") or ""
            row.depends_on_json = json.dumps(node.get("depends_on", {}).get("nodes", []))
            row.synced_at = now
        for row in db.scalars(select(DbtModel)).all():
            if row.unique_id not in current_ids:
                db.delete(row)
        for result in results.get("results", []):
            uid = result.get("unique_id", "unknown")
            node = nodes.get(uid, {})
            if node.get("resource_type") != "test":
                continue
            adapter = result.get("adapter_response") or {}
            row = db.scalar(select(DbtTestResult).where(DbtTestResult.unique_id == uid))
            if row is None:
                row = DbtTestResult(unique_id=uid, name=node.get("name", uid), status=result.get("status", "unknown"), message="", execution_time=0.0)
                db.add(row)
            row.name = node.get("name", uid)
            row.status = str(result.get("status", "unknown")).lower()
            row.message = str(result.get("message") or adapter.get("message") or "")
            row.execution_time = float(result.get("execution_time") or 0.0)
            row.checked_at = now
        db.commit()
    test_results = [r for r in results.get("results", []) if nodes.get(r.get("unique_id"), {}).get("resource_type") == "test"]
    print(f"Synced {len(models)} dbt models and {len(test_results)} dbt test results into governance.db")

if __name__ == "__main__":
    main()
