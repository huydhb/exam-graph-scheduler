"""Điều phối đọc/lưu thiết lập kỳ thi F11 và kiểm tra toàn vẹn cấu hình."""

from __future__ import annotations

import sqlite3
from datetime import date

from app.algorithms.coloring_result import check_fixed_assignments
from app.algorithms.validators import WEEKDAY_NAMES, validate_slot_times
from app.repositories import config_repo
from app.schemas.config import ExamConfig
from app.services.common import DomainValidationError, load_graph, resolve_dataset_id


def get_config(conn: sqlite3.Connection, dataset_id: str | None = None) -> ExamConfig:
    ds_id = resolve_dataset_id(conn, dataset_id)
    return config_repo.get_exam_config(conn, ds_id)


def update_config(
    conn: sqlite3.Connection, config: ExamConfig, dataset_id: str | None = None
) -> ExamConfig:
    ds_id = resolve_dataset_id(conn, dataset_id)
    prev_config = config_repo.get_exam_config(conn, ds_id)
    _validate_exam_config(conn, ds_id, config)
    saved = config_repo.save_exam_config(conn, ds_id, config)

    # Nếu danh sách/sức chứa/trạng thái bật phòng thay đổi và đã có lịch hiện hành,
    # tự động phân phòng lại để GET /api/schedule không hiển thị số liệu vượt sức chứa cũ.
    prev_rooms = [(r.room_id.strip(), r.capacity, r.active) for r in prev_config.rooms]
    next_rooms = [(r.room_id.strip(), r.capacity, r.active) for r in saved.rooms]
    if prev_rooms != next_rooms:
        from app.services.common import resolve_run_row
        from app.services.schedule_service import reallocate_rooms

        _, run_row = resolve_run_row(conn, dataset_id=ds_id)
        if run_row is not None:
            reallocate_rooms(conn, dataset_id=ds_id, run_id=run_row["run_id"], commit=False)

    conn.commit()
    return saved


def _validate_exam_config(conn: sqlite3.Connection, dataset_id: str, config: ExamConfig) -> None:
    try:
        date.fromisoformat(config.start_date)
    except ValueError as exc:
        raise DomainValidationError("Ngày bắt đầu kỳ thi không hợp lệ (cần YYYY-MM-DD).") from exc

    days_off = {d.strip().lower() for d in config.days_off}
    if not days_off.issubset(WEEKDAY_NAMES):
        raise DomainValidationError("Danh sách ngày nghỉ chứa tên thứ không hợp lệ.")
    if len(days_off) >= 7:
        raise DomainValidationError("Phải còn ít nhất một ngày thi trong tuần.")

    if len(config.slot_times) != config.slots_per_day:
        raise DomainValidationError(
            f"Số khung giờ ca ({len(config.slot_times)}) phải bằng số ca mỗi ngày ({config.slots_per_day})."
        )
    slot_issue = validate_slot_times([(s.start, s.end) for s in config.slot_times])
    if slot_issue:
        raise DomainValidationError(slot_issue)

    seen_rooms: set[str] = set()
    for r in config.rooms:
        rid = r.room_id.strip().lower()
        if not rid:
            raise DomainValidationError("Mã phòng không được để trống.")
        if rid in seen_rooms:
            raise DomainValidationError(f"Mã phòng '{r.room_id.strip()}' bị trùng.")
        seen_rooms.add(rid)

    graph, _ = load_graph(conn, dataset_id)
    seen_subjects: set[str] = set()
    fixed_map: dict[str, int] = {}
    for lk in config.fixed_assignments:
        sid = lk.subject_id.strip().upper()
        if sid in seen_subjects:
            raise DomainValidationError(f"Môn {sid} bị khóa lặp lại nhiều lần.")
        if lk.color_id >= config.max_slots:
            raise DomainValidationError(
                f"Môn {sid} khóa vào Ca {lk.color_id + 1} vượt quá số ca tối đa K = {config.max_slots}."
            )
        seen_subjects.add(sid)
        fixed_map[sid] = lk.color_id

    try:
        check_fixed_assignments(graph, fixed_map)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc
