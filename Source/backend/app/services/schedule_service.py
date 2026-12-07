"""Điều phối hiển thị thời khóa biểu và phân phòng lại (F05, F09)."""

from __future__ import annotations

import sqlite3

from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.validators import find_coloring_conflicts, find_heavy_students, slot_window
from app.repositories import config_repo, dataset_repo, run_repo
from app.schemas.schedule import (
    HeavyStudent,
    MoveConflict,
    MoveRequest,
    MoveResponse,
    RoomAllocation,
    Schedule,
    ScheduleWarning,
    SlotSchedule,
    StudentExam,
    StudentSchedule,
)
from app.services.common import (
    DomainValidationError,
    NotFoundError,
    group_students_by_subject,
    load_graph,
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


def move_subject(
    conn: sqlite3.Connection,
    payload: MoveRequest,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> MoveResponse:
    """Kiểm tra thử (dry_run) hoặc chuyển môn sang ca to_color, phân phòng lại và cập nhật DB (F09)."""
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    if run_row is None:
        raise DomainValidationError("Chưa có lịch thi hiện hành để chuyển ca.")

    rid = run_row["run_id"]
    subject_id = payload.subject_id.strip().upper()
    coloring = run_repo.load_run_coloring(conn, rid)
    if subject_id not in coloring:
        raise NotFoundError(f"Không tìm thấy môn '{subject_id}' trong lịch thi hiện hành.")

    config = config_repo.get_exam_config(conn, ds_id)
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}
    if subject_id in fixed_map:
        raise DomainValidationError(
            f"Môn {subject_id} đang bị khóa cố định ở Ca {fixed_map[subject_id] + 1}, không thể kéo đổi ca."
        )

    slot_times = [(s.start, s.end) for s in config.slot_times]
    try:
        slot_window(config.start_date, config.days_off, slot_times, payload.to_color)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc

    graph, enrollments = load_graph(conn, ds_id)
    students_of = group_students_by_subject(enrollments)
    moving_students = set(students_of.get(subject_id, []))

    conflicts: list[MoveConflict] = []
    for other in graph.order:
        if other == subject_id or coloring.get(other) != payload.to_color:
            continue
        shared = sorted(moving_students & set(students_of.get(other, [])))
        if shared:
            conflicts.append(MoveConflict(with_=other, student_ids=shared))

    if conflicts and not payload.force:
        return MoveResponse(ok=False, conflicts=conflicts, heavy_students=[])

    new_coloring = {**coloring, subject_id: payload.to_color}
    heavy = [
        HeavyStudent(**item)
        for item in find_heavy_students(
            enrollments,
            new_coloring,
            config.start_date,
            config.days_off,
            config.slots_per_day,
            config.max_exams_per_day,
        )
    ]

    if payload.dry_run or coloring[subject_id] == payload.to_color:
        return MoveResponse(ok=True, conflicts=conflicts, heavy_students=heavy)

    total_conflicts = len(find_coloring_conflicts(graph, new_coloring))
    colors_used = len(set(new_coloring.values()))
    exceeds_max = colors_used > config.max_slots or any(
        cid >= config.max_slots for cid in new_coloring.values()
    )
    is_valid = total_conflicts == 0 and not exceeds_max

    run_repo.update_subject_color(
        conn,
        run_id=rid,
        subject_id=subject_id,
        to_color=payload.to_color,
        colors_used=colors_used,
        total_conflicts=total_conflicts,
        is_valid=is_valid,
    )
    active_rooms = config_repo.load_active_rooms(conn, ds_id)
    slot_allocs = allocate_rooms(active_rooms, new_coloring, students_of, graph.order)
    run_repo.save_room_allocations(conn, run_id=rid, dataset_id=ds_id, slot_allocations=slot_allocs)
    conn.commit()
    return MoveResponse(ok=True, conflicts=conflicts, heavy_students=heavy)


def get_student_schedule(
    conn: sqlite3.Connection,
    mssv: str,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> StudentSchedule:
    """Tra cứu lịch thi cá nhân (ngày, giờ, phòng) theo MSSV (F09, F15)."""
    target_mssv = mssv.strip()
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    students_map = dataset_repo.load_students_map(conn, ds_id)
    if target_mssv not in students_map:
        raise NotFoundError(f"Không tìm thấy sinh viên có MSSV '{target_mssv}'.")
    if run_row is None:
        raise NotFoundError("Chưa có lịch thi cho bộ dữ liệu hiện hành.")

    rid = run_row["run_id"]
    config = config_repo.get_exam_config(conn, ds_id)
    slot_times = [(s.start, s.end) for s in config.slot_times]
    rows = run_repo.load_student_exams(conn, run_id=rid, dataset_id=ds_id, mssv=target_mssv)

    exams: list[StudentExam] = []
    for row in rows:
        exam_day, start_str, end_str = slot_window(
            config.start_date, config.days_off, slot_times, row["color_id"]
        )
        exams.append(
            StudentExam(
                subject_id=row["subject_id"],
                subject_name=row["subject_name"],
                color_id=row["color_id"],
                date=exam_day,
                start=start_str,
                end=end_str,
                room_id=row["room_id"],
            )
        )
    return StudentSchedule(mssv=target_mssv, full_name=students_map[target_mssv], exams=exams)
