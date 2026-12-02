"""Bộ dữ liệu và kết quả nhập file (F01, F10). Tên trường theo file 04 và F01_nhap_du_lieu.md."""

from typing import Literal

from pydantic import BaseModel, Field

DatasetSource = Literal["sample", "upload", "generated"]


class Dataset(BaseModel):
    dataset_id: str  # small | medium | large | counterexample | mã bộ tải lên
    name: str
    source: DatasetSource
    seed: int | None = None
    created_at: str  # ISO 8601


class DatasetSummary(BaseModel):
    students: int
    subjects: int
    enrollments: int
    rooms: int


class PreviewRow(BaseModel):
    """Một dòng xem trước; tên cột giữ theo file Excel (ma_mon, ten_mon)."""

    row: int
    mssv: str
    ma_mon: str
    ten_mon: str | None = None


class ImportIssue(BaseModel):
    """Lỗi (chặn dùng) hoặc cảnh báo (vẫn dùng được) khi nhập file."""

    row: int | None = None
    column: str | None = None
    message: str


class ImportResult(BaseModel):
    """Kết quả POST /api/datasets/import (F01)."""

    dataset_id: str
    summary: DatasetSummary
    preview: list[PreviewRow] = Field(default_factory=list)
    errors: list[ImportIssue] = Field(default_factory=list)
    warnings: list[ImportIssue] = Field(default_factory=list)
    can_use: bool


class SampleDataset(BaseModel):
    """Một phần tử của GET /api/datasets/samples (F10)."""

    dataset_id: str
    name: str
    subjects: int
    students: int
    edges: int


class GenerateRequest(BaseModel):
    """Body POST /api/datasets/generate (F10)."""

    subjects: int = Field(gt=0)
    students: int = Field(gt=0)
    per_student: tuple[int, int] = (3, 5)
    conflict_level: Literal["low", "medium", "high"] = "medium"
    seed: int = 42
