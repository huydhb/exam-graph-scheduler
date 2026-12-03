"""Tự xếp lịch: kiểm tra, khả thi, gợi ý (F12). Lịch đang xếp gửi lên dạng
``{"assignment": {"CTDL": 0, "LTDT": 1}, "k": 5}``; môn chưa xếp không có trong assignment.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

ColorId = Annotated[int, Field(ge=0)]


class AssignmentRequest(BaseModel):
    """Body chung của /api/validate, /api/hint, /api/practice/*."""

    assignment: dict[str, ColorId] = Field(default_factory=dict)  # subject_id -> color_id
    k: int | None = Field(default=None, gt=0)  # None → lấy max_slots từ cấu hình


class FeasibilityRequest(AssignmentRequest):
    respect_current: bool = False


class ConflictPair(BaseModel):
    a: str
    b: str
    student_count: int


class ValidationResult(BaseModel):
    """POST /api/validate."""

    conflicts: list[ConflictPair] = Field(default_factory=list)
    unassigned: list[str] = Field(default_factory=list)
    heavy_students: int = 0  # số SV thi từ max_exams_per_day môn trở lên trong ngày (ràng buộc mềm)


class FeasibilityResult(BaseModel):
    """POST /api/feasibility — 3 mức. Không kết luận 'no' chỉ vì heuristic thất bại."""

    result: Literal["yes", "no", "unknown"]
    reason: str
    clique: list[str] = Field(default_factory=list)
    sample_assignment: dict[str, int] | None = None


class HintAction(BaseModel):
    subject_id: str
    from_color: int | None = None
    to_color: int


class HintCandidate(BaseModel):
    subject_id: str
    dsat: int
    degree: int


class Hint(BaseModel):
    """POST /api/hint. Với swap, actions có 2 phần tử theo đúng thứ tự thực hiện;
    với need_new_slot và done, actions là []."""

    type: Literal["assign", "fix_conflict", "swap", "need_new_slot", "done"]
    actions: list[HintAction] = Field(default_factory=list)
    explanation: str
    candidates: list[HintCandidate] = Field(default_factory=list)


class AutoCompleteResult(BaseModel):
    """POST /api/practice/auto-complete: DSATUR điền tiếp phần còn lại."""

    assignment: dict[str, int]
    colors_used: int
