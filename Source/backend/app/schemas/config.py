"""Thiết lập kỳ thi (F11) và phòng thi. Tên trường theo 04_thiet_ke_du_lieu.md, mục 3.5–3.6."""

from pydantic import BaseModel, Field


class SlotTime(BaseModel):
    """Giờ của một ca trong ngày, định dạng HH:MM (giờ Việt Nam, UTC+7)."""

    start: str = Field(pattern=r"^\d{2}:\d{2}$")
    end: str = Field(pattern=r"^\d{2}:\d{2}$")


class Room(BaseModel):
    room_id: str
    capacity: int = Field(gt=0)
    building: str | None = None
    active: bool = True


class FixedAssignment(BaseModel):
    """Môn bị khóa vào một ca. color_id < max_slots; ca hiển thị là color_id + 1."""

    subject_id: str
    color_id: int = Field(ge=0)


class ExamConfig(BaseModel):
    start_date: str  # YYYY-MM-DD, ngày thi đầu tiên
    days_off: list[str] = Field(default_factory=list)  # ví dụ ["sunday"]
    slots_per_day: int = Field(gt=0)
    slot_times: list[SlotTime]
    max_slots: int = Field(gt=0)  # giới hạn K
    rooms: list[Room] = Field(default_factory=list)
    fixed_assignments: list[FixedAssignment] = Field(default_factory=list)
    max_exams_per_day: int = Field(gt=0)  # ngưỡng cảnh báo thi dồn
