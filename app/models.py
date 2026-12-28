from datetime import datetime, timezone
from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

def utcnow():
    return datetime.now(timezone.utc)

class Dataset(Base):
    __tablename__ = "datasets"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    source_system: Mapped[str] = mapped_column(String(120), default="Unknown")
    owner: Mapped[str] = mapped_column(String(120), default="Unassigned")
    classification: Mapped[str] = mapped_column(String(40), default="Internal")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    columns: Mapped[list["DatasetColumn"]] = relationship(back_populates="dataset", cascade="all, delete-orphan")
    quality_runs: Mapped[list["QualityRun"]] = relationship(back_populates="dataset", cascade="all, delete-orphan")

class DatasetColumn(Base):
    __tablename__ = "dataset_columns"
    id: Mapped[int] = mapped_column(primary_key=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120))
    data_type: Mapped[str] = mapped_column(String(60), default="string")
    description: Mapped[str] = mapped_column(Text, default="")
    nullable: Mapped[bool] = mapped_column(Boolean, default=True)
    dataset: Mapped[Dataset] = relationship(back_populates="columns")

class GlossaryTerm(Base):
    __tablename__ = "glossary_terms"
    id: Mapped[int] = mapped_column(primary_key=True)
    term: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    definition: Mapped[str] = mapped_column(Text)
    steward: Mapped[str] = mapped_column(String(120), default="Unassigned")
    domain: Mapped[str] = mapped_column(String(120), default="General")

class LineageEdge(Base):
    __tablename__ = "lineage_edges"
    id: Mapped[int] = mapped_column(primary_key=True)
    source_dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"))
    target_dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"))
    transformation: Mapped[str] = mapped_column(Text, default="")

class QualityRun(Base):
    __tablename__ = "quality_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id", ondelete="CASCADE"))
    filename: Mapped[str] = mapped_column(String(255))
    row_count: Mapped[int] = mapped_column(Integer)
    issue_count: Mapped[int] = mapped_column(Integer)
    quality_score: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    issues: Mapped[list["QualityIssue"]] = relationship(back_populates="run", cascade="all, delete-orphan")
    dataset: Mapped[Dataset] = relationship(back_populates="quality_runs")

class QualityIssue(Base):
    __tablename__ = "quality_issues"
    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("quality_runs.id", ondelete="CASCADE"))
    rule: Mapped[str] = mapped_column(String(100))
    column_name: Mapped[str] = mapped_column(String(120), default="*")
    issue_count: Mapped[int] = mapped_column(Integer)
    details: Mapped[str] = mapped_column(Text, default="")
    run: Mapped[QualityRun] = relationship(back_populates="issues")


class DbtModel(Base):
    __tablename__ = "dbt_models"
    id: Mapped[int] = mapped_column(primary_key=True)
    unique_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    schema_name: Mapped[str] = mapped_column(String(120), default="")
    database_name: Mapped[str] = mapped_column(String(120), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    path: Mapped[str] = mapped_column(String(500), default="")
    depends_on_json: Mapped[str] = mapped_column(Text, default="[]")
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class DbtTestResult(Base):
    __tablename__ = "dbt_test_results"
    id: Mapped[int] = mapped_column(primary_key=True)
    unique_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(40))
    message: Mapped[str] = mapped_column(Text, default="")
    execution_time: Mapped[float] = mapped_column(Float, default=0.0)
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
