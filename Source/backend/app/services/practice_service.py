"""Điều phối các nghiệp vụ tự xếp lịch tương tác F12 (validate, hint, feasibility, auto-complete, save)."""

from __future__ import annotations

import sqlite3

from app.algorithms.dsatur import dsatur
from app.algorithms.feasibility import check_k_feasibility
from app.algorithms.graph_builder import Graph
from app.algorithms.hint import suggest_next_hint
from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.validators import (
    exam_date_for_slot,
    find_coloring_conflicts,
    find_heavy_students,
    find_unassigned_subjects,
    slot_window,
)
from app.repositories import config_repo, dataset_repo, run_repo
from app.schemas.graph import ConflictEdge, SubjectNode
from app.schemas.practice import (
    AssignmentRequest,
    AutoCompleteResult,
    ConflictPair,
    FeasibilityRequest,
    FeasibilityResult,
    Hint,
    ValidationResult,
)
from app.schemas.run import AlgorithmRun, RunMetrics
from app.services.common import (
    DomainValidationError,
    group_students_by_subject,
    load_graph,
    resolve_dataset_id,
)


def _normalize_assignment(graph: Graph, raw: dict[str, int]) -> dict[str, int]:
    """Chuẩn hóa mã môn in hoa và đảm bảo mọi môn trong assignment đều tồn tại trong đồ thị."""
    normalized: dict[str, int] = {}
    for key, cid in raw.items():
        sid = key.strip().upper()
        if sid not in graph.index:
            raise DomainValidationError(f"Môn '{key}' không tồn tại trong bộ dữ liệu hiện hành.")
        if sid in normalized and normalized[sid] != cid:
            raise DomainValidationError(f"Môn '{sid}' bị gửi trùng nhiều ca khác nhau trong yêu cầu.")
        normalized[sid] = cid
    return normalized


def _check_fixed_mismatch(assignment: dict[str, int], fixed_map: dict[str, int]) -> None:
    """Ném DomainValidationError nếu assignment đặt môn bị khóa sang ca khác ca khóa F11."""
    for sid, locked_color in fixed_map.items():
        if sid in assignment and assignment[sid] != locked_color:
            raise DomainValidationError(
                f"Môn {sid} đang ở Ca {assignment[sid] + 1}, trái với ca khóa cố định Ca {locked_color + 1}."
            )


def validate_assignment(
    conn: sqlite3.Connection,
    payload: AssignmentRequest,
    *,
    dataset_id: str | None = None,
) -> ValidationResult:
    """POST /api/validate — kiểm tra xung đột, môn chưa xếp và số SV thi dày trong ngày."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, enrollments = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    assignment = _normalize_assignment(graph, payload.assignment)

    for cid in set(assignment.values()):
        try:
            exam_date_for_slot(config.start_date, config.days_off, config.slots_per_day, cid)
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc

    conflicts = [
        ConflictPair(a=u, b=v, student_count=w)
        for u, v, w in find_coloring_conflicts(graph, assignment)
    ]
    unassigned = find_unassigned_subjects(graph, assignment)
    heavy = find_heavy_students(
        enrollments,
        assignment,
        config.start_date,
        config.days_off,
        config.slots_per_day,
        config.max_exams_per_day,
    )
    heavy_students = len({item["mssv"] for item in heavy})
    return ValidationResult(
        conflicts=conflicts,
        unassigned=unassigned,
        heavy_students=heavy_students,
    )


def get_hint(
    conn: sqlite3.Connection,
    payload: AssignmentRequest,
    *,
    dataset_id: str | None = None,
) -> Hint:
    """POST /api/hint — gợi ý bước tiếp theo (một bước DSATUR có tôn trọng khóa ca F11)."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, _ = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    assignment = _normalize_assignment(graph, payload.assignment)
    k = payload.k if payload.k is not None else config.max_slots
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}

    try:
        result = suggest_next_hint(graph, assignment, k=k, fixed=fixed_map)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc
    return Hint(**result)


def check_feasibility(
    conn: sqlite3.Connection,
    payload: FeasibilityRequest,
    *,
    dataset_id: str | None = None,
) -> FeasibilityResult:
    """POST /api/feasibility — kiểm tra khả năng xếp lịch trong K ca (yes / no / unknown)."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, _ = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    assignment = _normalize_assignment(graph, payload.assignment)
    k = payload.k if payload.k is not None else config.max_slots
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}

    try:
        result = check_k_feasibility(
            graph,
            k,
            assignment=assignment,
            fixed=fixed_map,
            respect_current=payload.respect_current,
        )
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc
    return FeasibilityResult(**result)


def auto_complete_practice(
    conn: sqlite3.Connection,
    payload: AssignmentRequest,
    *,
    dataset_id: str | None = None,
) -> AutoCompleteResult:
    """POST /api/practice/auto-complete — chạy DSATUR điền tiếp các môn chưa xếp."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, _ = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}
    assignment = _normalize_assignment(graph, payload.assignment)

    for cid in set(assignment.values()):
        try:
            exam_date_for_slot(config.start_date, config.days_off, config.slots_per_day, cid)
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc

    _check_fixed_mismatch(assignment, fixed_map)
    conflicts = find_coloring_conflicts(graph, assignment)
    if conflicts:
        u, v, shared = conflicts[0]
        raise DomainValidationError(
            f"Lịch đang xếp có xung đột ({u} và {v} trùng {shared} sinh viên cùng ca), "
            f"hãy gỡ xung đột trước khi điền tự động."
        )

    merged_fixed = {**fixed_map, **assignment}
    try:
        coloring = dsatur(graph, fixed=merged_fixed, record_steps=False)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc

    return AutoCompleteResult(
        assignment=dict(coloring.color),
        colors_used=coloring.colors_used,
    )


def save_practice_schedule(
    conn: sqlite3.Connection,
    payload: AssignmentRequest,
    *,
    dataset_id: str | None = None,
) -> AlgorithmRun:
    """POST /api/practice/save — kiểm chứng lịch tự xếp, lưu với algorithm='manual', phân phòng và đặt làm lịch hiện hành."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, enrollments = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    assignment = _normalize_assignment(graph, payload.assignment)
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}

    unassigned = find_unassigned_subjects(graph, assignment)
    if unassigned:
        preview = ", ".join(unassigned[:5])
        suffix = "..." if len(unassigned) > 5 else ""
        raise DomainValidationError(
            f"Còn {len(unassigned)} môn chưa được xếp ca ({preview}{suffix}). "
            f"Vui lòng xếp đủ tất cả các môn trước khi lưu."
        )

    _check_fixed_mismatch(assignment, fixed_map)

    conflicts = find_coloring_conflicts(graph, assignment)
    if conflicts:
        u, v, shared = conflicts[0]
        raise DomainValidationError(
            f"Lịch đang có {len(conflicts)} cặp môn trùng sinh viên "
            f"(ví dụ {u} và {v} chung {shared} sinh viên), không thể lưu."
        )

    slot_times = [(s.start, s.end) for s in config.slot_times]
    for cid in set(assignment.values()):
        try:
            slot_window(config.start_date, config.days_off, slot_times, cid)
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc

    colors_used = len(set(assignment.values()))
    exceeds_max_slots = colors_used > config.max_slots or any(
        cid >= config.max_slots for cid in assignment.values()
    )
    is_valid = not exceeds_max_slots

    active_rooms = config_repo.load_active_rooms(conn, ds_id)
    students_of = group_students_by_subject(enrollments)
    slot_allocs = allocate_rooms(active_rooms, assignment, students_of, graph.order)

    run_id = run_repo.save_run(
        conn,
        dataset_id=ds_id,
        algorithm="manual",
        color=assignment,
        steps=[],
        execution_time_ms=0.0,
        total_conflicts=0,
        is_valid=is_valid,
        slot_allocations=slot_allocs,
    )
    dataset_repo.set_active_run(conn, ds_id, run_id)
    conn.commit()

    rooms_by_subject: dict[str, list[str]] = {}
    for slot in slot_allocs:
        for alloc in slot.allocations:
            if alloc.room_id is not None:
                rooms_by_subject.setdefault(alloc.subject_id, []).append(alloc.room_id)

    nodes = [
        SubjectNode(
            id=v,
            name=graph.names[v],
            student_count=graph.student_count[v],
            degree=graph.degree(v),
            color_id=assignment.get(v),
            room_ids=rooms_by_subject.get(v, []),
        )
        for v in graph.order
    ]
    edges = [ConflictEdge(source=u, target=v, weight=w) for u, v, w in graph.edge_list()]
    return AlgorithmRun(
        run_id=run_id,
        algorithm="manual",
        nodes=nodes,
        edges=edges,
        steps=[],
        metrics=RunMetrics(
            colors_used=colors_used,
            execution_time_ms=0.0,
            total_conflicts=0,
            is_valid=is_valid,
        ),
    )
