"""Lịch thi, phân phòng và lịch cá nhân (F05, F09, F15)."""

from pydantic import BaseModel, Field


class RoomAllocation(BaseModel):
    subject_id: str
    room_id: str | None  # None khi thiếu phòng (sinh viên chưa có ghế)
    student_count: int = Field(ge=0)


class SlotSchedule(BaseModel):
    color_id: int
    date: str  # YYYY-MM-DD
    start: str  # HH:MM
    end: str
    allocations: list[RoomAllocation] = Field(default_factory=list)


class ScheduleWarning(BaseModel):
    color_id: int
    message: str  # ví dụ "Ca 4 thiếu 25 chỗ ngồi"
    shortage: int | None = None  # số chỗ còn thiếu


class Schedule(BaseModel):
    """GET /api/schedule."""

    run_id: str | None = None
    slots: list[SlotSchedule]
    warnings: list[ScheduleWarning] = Field(default_factory=list)
    heavy_students: list["HeavyStudent"] = Field(default_factory=list)


class MoveRequest(BaseModel):
    """Body POST /api/schedule/move (F09)."""

    subject_id: str
    to_color: int = Field(ge=0)
    dry_run: bool = True
    force: bool = False


class MoveConflict(BaseModel):
    with_: str = Field(alias="with")  # môn đang ở ca đích có chung sinh viên
    student_ids: list[str]

    model_config = {"populate_by_name": True}


class HeavyStudent(BaseModel):
    """Sinh viên thi từ max_exams_per_day môn trở lên trong cùng một ngày."""

    mssv: str
    date: str
    subject_ids: list[str]


class MoveResponse(BaseModel):
    ok: bool
    conflicts: list[MoveConflict] = Field(default_factory=list)
    heavy_students: list[HeavyStudent] = Field(default_factory=list)


class StudentExam(BaseModel):
    subject_id: str
    subject_name: str
    color_id: int
    date: str
    start: str
    end: str
    room_id: str | None = None


class StudentSchedule(BaseModel):
    """GET /api/students/{mssv}/schedule (dùng chung với F15)."""

    mssv: str
    full_name: str | None = None
    exams: list[StudentExam] = Field(default_factory=list)
