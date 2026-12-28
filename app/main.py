import json
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, func
from .database import Base, engine, get_db
from . import models, schemas
from .quality import profile_csv

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Enterprise Data Governance & Quality Platform", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def dashboard():
    with open("static/index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/datasets", status_code=201)
def create_dataset(payload: schemas.DatasetCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.Dataset).where(models.Dataset.name == payload.name)):
        raise HTTPException(409, "A dataset with this name already exists.")
    item = models.Dataset(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@app.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    return db.scalars(select(models.Dataset).options(selectinload(models.Dataset.columns)).order_by(models.Dataset.name)).all()

@app.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    item = db.scalar(select(models.Dataset).where(models.Dataset.id == dataset_id).options(selectinload(models.Dataset.columns)))
    if not item: raise HTTPException(404, "Dataset not found.")
    return item


@app.get("/datasets/{dataset_id}/columns")
def list_columns(dataset_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Dataset, dataset_id):
        raise HTTPException(404, "Dataset not found.")
    return db.scalars(select(models.DatasetColumn).where(models.DatasetColumn.dataset_id == dataset_id).order_by(models.DatasetColumn.name)).all()

@app.post("/datasets/{dataset_id}/columns", status_code=201)
def add_column(dataset_id: int, payload: schemas.ColumnCreate, db: Session = Depends(get_db)):
    dataset = db.get(models.Dataset, dataset_id)
    if not dataset: raise HTTPException(404, "Dataset not found.")
    if db.scalar(select(models.DatasetColumn).where(models.DatasetColumn.dataset_id == dataset_id, models.DatasetColumn.name == payload.name)):
        raise HTTPException(409, "This column is already documented for the dataset.")
    col = models.DatasetColumn(dataset_id=dataset_id, **payload.model_dump())
    db.add(col); db.commit(); db.refresh(col)
    return col

@app.post("/glossary", status_code=201)
def create_glossary_term(payload: schemas.GlossaryCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.GlossaryTerm).where(models.GlossaryTerm.term == payload.term)):
        raise HTTPException(409, "Glossary term already exists.")
    term = models.GlossaryTerm(**payload.model_dump())
    db.add(term); db.commit(); db.refresh(term)
    return term

@app.get("/glossary")
def list_glossary(db: Session = Depends(get_db)):
    return db.scalars(select(models.GlossaryTerm).order_by(models.GlossaryTerm.term)).all()

@app.post("/lineage", status_code=201)
def create_lineage(payload: schemas.LineageCreate, db: Session = Depends(get_db)):
    if payload.source_dataset_id == payload.target_dataset_id:
        raise HTTPException(400, "Source and target datasets must be different.")
    if not db.get(models.Dataset, payload.source_dataset_id) or not db.get(models.Dataset, payload.target_dataset_id):
        raise HTTPException(404, "Both datasets must exist.")
    edge = models.LineageEdge(**payload.model_dump())
    db.add(edge); db.commit(); db.refresh(edge)
    return edge

@app.get("/lineage")
def list_lineage(db: Session = Depends(get_db)):
    edges = db.scalars(select(models.LineageEdge)).all()
    return [{
        "id": e.id, "source_dataset_id": e.source_dataset_id,
        "target_dataset_id": e.target_dataset_id, "transformation": e.transformation
    } for e in edges]

@app.post("/datasets/{dataset_id}/quality-runs", status_code=201)
async def run_quality(dataset_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    dataset = db.get(models.Dataset, dataset_id)
    if not dataset: raise HTTPException(404, "Dataset not found.")
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Please upload a CSV file.")
    try:
        result = profile_csv(file.file)
    except Exception as exc:
        raise HTTPException(400, f"Could not process CSV: {exc}")
    run = models.QualityRun(
        dataset_id=dataset_id, filename=file.filename,
        row_count=result["row_count"], issue_count=sum(i["issue_count"] for i in result["issues"]),
        quality_score=result["quality_score"]
    )
    db.add(run); db.flush()
    for issue in result["issues"]:
        db.add(models.QualityIssue(run_id=run.id, **issue))
    db.commit(); db.refresh(run)
    return {
        "run_id": run.id, "dataset": dataset.name, "filename": run.filename,
        "row_count": run.row_count, "quality_score": run.quality_score,
        "issues": result["issues"], "columns_detected": result["columns"]
    }

@app.get("/datasets/{dataset_id}/quality-runs")
def quality_history(dataset_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Dataset, dataset_id): raise HTTPException(404, "Dataset not found.")
    runs = db.scalars(select(models.QualityRun).where(models.QualityRun.dataset_id == dataset_id).options(selectinload(models.QualityRun.issues)).order_by(models.QualityRun.created_at.desc())).all()
    return [{
        "id": r.id, "filename": r.filename, "row_count": r.row_count,
        "issue_count": r.issue_count, "quality_score": r.quality_score,
        "created_at": r.created_at, "issues": r.issues
    } for r in runs]


@app.get("/dbt/summary")
def dbt_summary(db: Session = Depends(get_db)):
    model_count = db.scalar(select(func.count(models.DbtModel.id))) or 0
    test_count = db.scalar(select(func.count(models.DbtTestResult.id))) or 0
    passed = db.scalar(select(func.count(models.DbtTestResult.id)).where(models.DbtTestResult.status == "pass")) or 0
    failed = db.scalar(select(func.count(models.DbtTestResult.id)).where(models.DbtTestResult.status.in_(["fail", "error"]))) or 0
    warned = db.scalar(select(func.count(models.DbtTestResult.id)).where(models.DbtTestResult.status == "warn")) or 0
    last_model = db.scalar(select(func.max(models.DbtModel.synced_at)))
    last_test = db.scalar(select(func.max(models.DbtTestResult.checked_at)))
    return {"model_count": model_count, "test_count": test_count, "passed": passed, "failed": failed, "warned": warned, "last_synced_at": str(max([x for x in [last_model, last_test] if x is not None], default=""))}

@app.get("/dbt/models")
def list_dbt_models(db: Session = Depends(get_db)):
    rows = db.scalars(select(models.DbtModel).order_by(models.DbtModel.name)).all()
    return [{"unique_id": r.unique_id, "name": r.name, "schema": r.schema_name, "database": r.database_name, "description": r.description, "path": r.path, "depends_on": json.loads(r.depends_on_json or "[]"), "synced_at": r.synced_at} for r in rows]

@app.get("/dbt/tests")
def list_dbt_tests(db: Session = Depends(get_db)):
    rows = db.scalars(select(models.DbtTestResult).order_by(models.DbtTestResult.name)).all()
    return [{"unique_id": r.unique_id, "name": r.name, "status": r.status, "message": r.message, "execution_time": r.execution_time, "checked_at": r.checked_at} for r in rows]

@app.get("/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    dataset_count = db.scalar(select(func.count(models.Dataset.id))) or 0
    term_count = db.scalar(select(func.count(models.GlossaryTerm.id))) or 0
    run_count = db.scalar(select(func.count(models.QualityRun.id))) or 0
    avg_score = db.scalar(select(func.avg(models.QualityRun.quality_score)))
    recent = db.scalars(select(models.QualityRun).options(selectinload(models.QualityRun.dataset)).order_by(models.QualityRun.created_at.desc()).limit(5)).all()
    return {
        "dataset_count": dataset_count, "glossary_term_count": term_count,
        "quality_run_count": run_count, "average_quality_score": round(avg_score, 2) if avg_score is not None else None,
        "recent_runs": [{
            "dataset": r.dataset.name, "filename": r.filename,
            "quality_score": r.quality_score, "issue_count": r.issue_count
        } for r in recent]
    }
