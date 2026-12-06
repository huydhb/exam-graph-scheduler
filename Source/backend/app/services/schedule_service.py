"""Điều phối hiển thị thời khóa biểu và phân phòng lại (F05, F09)."""

from __future__ import annotations

import sqlite3

from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.validators import find_heavy_students, slot_window
from app.repositories import config_repo, dataset_repo, run_repo
from app.schemas.schedule import (
    HeavyStudent,
    RoomAllocation,
    Schedule,
    ScheduleWarning,
    SlotSchedule,
)
from app.services.common import (
    DomainValidationError,
    group_students_by_subject,
    resolve_run_row,
)


def get_schedule(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> Schedule:
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    if run_row is None:
        return Schedule(run_id=None, slots=[], warnings=[], heavy_students=[])

    rid = run_row["run_id"]
    config = config_repo.get_exam_config(conn, ds_id)
    slot_times = [(s.start, s.end) for s in config.slot_times]
    alloc_rows = run_repo.load_run_allocations(conn, rid)
    coloring = run_repo.load_run_coloring(conn, rid)
    enrollments = dataset_repo.load_enrollments(conn, ds_id)

    by_color: dict[int, list[RoomAllocation]] = {c: [] for c in set(coloring.values())}
    shortage_by_slot: dict[int, list[tuple[str, int]]] = {}
    for row in alloc_rows:
        cid = row["color_id"]
        by_color.setdefault(cid, []).append(
            RoomAllocation(
                subject_id=row["subject_id"],
                room_id=row["room_id"],
                student_count=row["student_count"],
            )
        )
        if row["room_id"] is None and row["student_count"] > 0:
            shortage_by_slot.setdefault(cid, []).append((row["subject_id"], row["student_count"]))

    slots: list[SlotSchedule] = []
    warnings: list[ScheduleWarning] = []
    for cid in sorted(by_color):
        exam_day, start_str, end_str = slot_window(
            config.start_date, config.days_off, slot_times, cid
        )
        slots.append(
            SlotSchedule(
                color_id=cid,
                date=exam_day,
                start=start_str,
                end=end_str,
                allocations=by_color[cid],
            )
        )
        if cid in shortage_by_slot:
            missing = sum(n for _, n in shortage_by_slot[cid])
            detail = ", ".join(f"{sid} thiếu {n}" for sid, n in shortage_by_slot[cid])
            warnings.append(
                ScheduleWarning(
                    color_id=cid,
                    shortage=missing,
                    message=(
                        f"Ca {cid + 1} thiếu {missing} chỗ ngồi ({detail}). "
                        f"Có thể thêm phòng, tăng số ca hoặc chuyển một môn sang ca khác."
                    ),
                )
            )

    if by_color:
        max_assigned = max(by_color)
        if len(by_color) > config.max_slots or max_assigned >= config.max_slots:
            warnings.append(
                ScheduleWarning(
                    color_id=max_assigned,
                    shortage=None,
                    message=(
                        f"Lịch thi đang dùng {len(by_color)} ca (tới Ca {max_assigned + 1}), "
                        f"vượt giới hạn tối đa K = {config.max_slots} ca."
                    ),
                )
            )

    heavy = find_heavy_students(
        enrollments,
        coloring,
        config.start_date,
        config.days_off,
        config.slots_per_day,
        config.max_exams_per_day,
    )
    return Schedule(
        run_id=rid,
        slots=slots,
        warnings=warnings,
        heavy_students=[HeavyStudent(**item) for item in heavy],
    )


def reallocate_rooms(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
    commit: bool = True,
) -> Schedule:
    """Chạy lại phân phòng FFD cho lịch hiện hành với danh sách phòng đang bật ở F11."""
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    if run_row is None:
        raise DomainValidationError("Chưa có lịch thi hiện hành để phân phòng.")

    rid = run_row["run_id"]
    subjects_order = [sid for sid, _ in dataset_repo.load_subjects(conn, ds_id)]
    enrollments = dataset_repo.load_enrollments(conn, ds_id)
    coloring = run_repo.load_run_coloring(conn, rid)
    active_rooms = config_repo.load_active_rooms(conn, ds_id)

    slot_allocs = allocate_rooms(
        active_rooms, coloring, group_students_by_subject(enrollments), subjects_order
    )
    run_repo.save_room_allocations(conn, run_id=rid, dataset_id=ds_id, slot_allocations=slot_allocs)
    if commit:
        conn.commit()
    return get_schedule(conn, dataset_id=ds_id, run_id=rid)
