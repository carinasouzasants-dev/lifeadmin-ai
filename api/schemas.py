from typing import Literal

from pydantic import BaseModel, Field


class Health(BaseModel):
    status: str
    model: str
    model_configured: bool


class DocumentOut(BaseModel):
    name: str
    type: str
    warning: str | None
    is_dataset: bool
    characters: int
    preview: str
    preview_truncated: bool


class UploadError(BaseModel):
    name: str
    message: str


class UploadResult(BaseModel):
    added: list[DocumentOut]
    errors: list[UploadError]


class NumericOut(BaseModel):
    column: str
    count: int
    total: float
    mean: float
    minimum: float
    maximum: float


class CategoryOut(BaseModel):
    category: str
    total: float


class DatasetOut(BaseModel):
    name: str
    rows: int
    columns: list[str]
    numeric: list[NumericOut]
    breakdown: list[CategoryOut]
    breakdown_value_column: str | None
    breakdown_category_column: str | None
    sample: list[dict]
    sample_truncated: bool
    warning: str | None
    total_rows_ignored: int


class TaskOut(BaseModel):
    id: str
    title: str
    due_date: str
    source_name: str
    evidence: str
    status: Literal["proposed", "confirmed", "dismissed"]


class TaskUpdate(BaseModel):
    status: Literal["proposed", "confirmed", "dismissed"]


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class SourceOut(BaseModel):
    label: str
    content: str


class Answer(BaseModel):
    answer: str
    sources: list[SourceOut]
    model_called: bool
