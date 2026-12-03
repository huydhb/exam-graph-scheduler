"""Kết quả chạy thuật toán tô màu (F04, F07).

Quy ước: ``colors_used`` là "số ca thuật toán dùng" (cận trên của chi(G)),
KHÔNG gọi là sắc số.
"""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.graph import ConflictEdge, SubjectNode

Algorithm = Literal["welsh_powell", "dsatur", "manual"]


class StepLog(BaseModel):
    """Một bước của thuật toán; frontend chỉ phát lại, không tự tính lại."""

    step: int
    algorithm: Algorithm
    active_node: str
    is_fixed: bool = False  # True: bước khóa ca cố định (F11), không do thuật toán chọn
    dsat_value: int | None = None  # d_sat của đỉnh đang xét (None với Welsh–Powell)
    dsat_snapshot: dict[str, int] | None = None  # d_sat các đỉnh chưa tô; None với Welsh–Powell
    assigned_color: int
    explanation: str  # tiếng Việt


class RunMetrics(BaseModel):
    colors_used: int  # số ca thuật toán dùng
    execution_time_ms: float
    total_conflicts: int
    is_valid: bool


class AlgorithmRun(BaseModel):
    """POST /api/runs → kết quả + nhật ký từng bước."""

    run_id: str
    algorithm: Algorithm
    nodes: list[SubjectNode]
    edges: list[ConflictEdge]
    steps: list[StepLog] = Field(default_factory=list)
    metrics: RunMetrics


class RunRequest(BaseModel):
    """Body POST /api/runs."""

    algorithm: Literal["welsh_powell", "dsatur"]
    dataset_id: str | None = None  # bỏ trống → lấy từ app_state
