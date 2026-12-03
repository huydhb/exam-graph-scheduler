"""Đồ thị xung đột (F02, F03). Đỉnh = môn thi, cạnh = hai môn có chung ít nhất 1 sinh viên."""

from typing import Literal

from pydantic import BaseModel, Field


class SubjectNode(BaseModel):
    id: str  # subject_id, chữ hoa
    name: str
    student_count: int = Field(ge=0)
    degree: int = Field(ge=0)  # deg(v) = số môn kề
    color_id: int | None = None  # None khi chưa tô; ca hiển thị là color_id + 1
    room_ids: list[str] = Field(default_factory=list)


class ConflictEdge(BaseModel):
    source: str
    target: str
    weight: int = Field(ge=1)  # số sinh viên học chung


class GraphMetrics(BaseModel):
    vertices: int
    edges: int
    density: float  # 2|E| / (|V|(|V|-1)), bằng 0.0 nếu |V| < 2
    max_degree: int
    isolated: list[str] = Field(default_factory=list)


class GraphResponse(BaseModel):
    """GET /api/graph."""

    nodes: list[SubjectNode]
    edges: list[ConflictEdge]
    metrics: GraphMetrics
    components: list[list[str]] = Field(default_factory=list)  # F03, sắp theo kích thước giảm dần
    algorithm: Literal["welsh_powell", "dsatur", "manual"] | None = None  # lịch hiện hành (nếu có)
