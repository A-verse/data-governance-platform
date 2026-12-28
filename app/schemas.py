from pydantic import BaseModel, Field, ConfigDict

class DatasetCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    source_system: str = "Unknown"
    owner: str = "Unassigned"
    classification: str = "Internal"

class ColumnCreate(BaseModel):
    name: str
    data_type: str = "string"
    description: str = ""
    nullable: bool = True

class GlossaryCreate(BaseModel):
    term: str
    definition: str
    steward: str = "Unassigned"
    domain: str = "General"

class LineageCreate(BaseModel):
    source_dataset_id: int
    target_dataset_id: int
    transformation: str = ""

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
