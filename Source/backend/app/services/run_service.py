"""Điều phối chạy thuật toán tô màu (F04, F07), kiểm chứng và phân phòng (F05)."""

from __future__ import annotations

import sqlite3
import time
from typing import Literal

from app.algorithms.dsatur import dsatur
from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.validators import find_coloring_conflicts, find_unassigned_subjects
from app.algorithms.welsh_powell import welsh_powell
from app.repositories import config_repo, dataset_repo, run_repo
from app.schemas.graph import ConflictEdge, SubjectNode
from app.schemas.run import AlgorithmRun, RunMetrics, StepLog
from app.services.common import (
    DomainValidationError,
    group_students_by_subject,
    load_graph,
    resolve_dataset_id,
)


def execute_coloring_run(
    conn: sqlite3.Connection,
    *,
    algorithm: Literal["welsh_powell", "dsatur"],
    dataset_id: str | None = None,
) -> AlgorithmRun:
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, enrollments = load_graph(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}

    runner = dsatur if algorithm == "dsatur" else welsh_powell
    start_ns = time.perf_counter_ns()
    try:
        coloring = runner(graph, fixed=fixed_map, record_steps=True)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc
    elapsed_ms = (time.perf_counter_ns() - start_ns) / 1_000_000.0

    conflicts = find_coloring_conflicts(graph, coloring.color)
    unassigned = find_unassigned_subjects(graph, coloring.color)
    exceeds_max_slots = (
        coloring.colors_used > config.max_slots
        or any(cid >= config.max_slots for cid in coloring.color.values())
    )
    is_valid = len(conflicts) == 0 and len(unassigned) == 0 and not exceeds_max_slots

    active_rooms = config_repo.load_active_rooms(conn, ds_id)
    students_of = group_students_by_subject(enrollments)
    slot_allocs = allocate_rooms(active_rooms, coloring.color, students_of, graph.order)

    run_id = run_repo.save_run(
        conn,
        dataset_id=ds_id,
        algorithm=algorithm,
        color=coloring.color,
        steps=coloring.steps,
        execution_time_ms=elapsed_ms,
        total_conflicts=len(conflicts),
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
            color_id=coloring.color.get(v),
            room_ids=rooms_by_subject.get(v, []),
        )
        for v in graph.order
    ]
    edges = [ConflictEdge(source=u, target=v, weight=w) for u, v, w in graph.edge_list()]
    return AlgorithmRun(
        run_id=run_id,
        algorithm=algorithm,
        nodes=nodes,
        edges=edges,
        steps=[StepLog(**step) for step in coloring.steps],
        metrics=RunMetrics(
            colors_used=coloring.colors_used,
            execution_time_ms=round(elapsed_ms, 4),
            total_conflicts=len(conflicts),
            is_valid=is_valid,
        ),
    )
