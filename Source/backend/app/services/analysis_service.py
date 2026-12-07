"""Điều phối các nghiệp vụ phân tích và so sánh thuật toán (F13 clique, F14 thứ tự ngẫu nhiên, F08 benchmark)."""

from __future__ import annotations

import sqlite3
import time
from typing import Callable, Literal

from app.algorithms.clique import analyze_lower_bound, find_max_clique
from app.algorithms.coloring_result import ColoringResult
from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import Graph
from app.algorithms.random_orders import evaluate_random_orders
from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.validators import (
    find_coloring_conflicts,
    find_heavy_students,
    find_unassigned_subjects,
)
from app.algorithms.welsh_powell import welsh_powell
from app.repositories import config_repo, dataset_repo
from app.schemas.analysis import (
    Benchmark,
    BenchmarkDataset,
    BenchmarkResult,
    LowerBound,
    RandomOrders,
)
from app.services.common import (
    DomainValidationError,
    group_students_by_subject,
    load_graph,
    resolve_dataset_id,
)

BENCHMARK_REPEATS = 5


def get_lower_bound(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
) -> LowerBound:
    """GET /api/lower-bound (F13) — phân tích cận dưới clique trên đồ thị xung đột thuần G."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, _ = load_graph(conn, ds_id)
    return LowerBound(**analyze_lower_bound(graph))


def get_random_orders(
    conn: sqlite3.Connection,
    *,
    n: int = 100,
    seed: int = 42,
    dataset_id: str | None = None,
) -> RandomOrders:
    """GET /api/random-orders (F14) — tô tham lam theo n thứ tự đỉnh ngẫu nhiên trên đồ thị thuần G."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, _ = load_graph(conn, ds_id)
    try:
        result = evaluate_random_orders(graph, n=n, seed=seed)
    except ValueError as exc:
        raise DomainValidationError(str(exc)) from exc
    return RandomOrders(**result)


def _measure_coloring_median(
    runner: Callable[..., ColoringResult],
    graph: Graph,
    fixed_map: dict[str, int],
) -> tuple[ColoringResult, float]:
    """Chạy thuật toán lặp 5 lần (tắt ghi log bước) và lấy trung vị thời gian (ms)."""
    times_ms: list[float] = []
    last_result: ColoringResult | None = None
    for _ in range(BENCHMARK_REPEATS):
        start_ns = time.perf_counter_ns()
        try:
            last_result = runner(graph, fixed=fixed_map, record_steps=False)
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc
        times_ms.append((time.perf_counter_ns() - start_ns) / 1_000_000.0)
    assert last_result is not None
    median_ms = round(sorted(times_ms)[BENCHMARK_REPEATS // 2], 4)
    return last_result, median_ms


def get_benchmark(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
) -> Benchmark:
    """GET /api/benchmark (F08) — so sánh Welsh–Powell và DSATUR trên cùng bộ dữ liệu và cấu hình."""
    ds_id = resolve_dataset_id(conn, dataset_id)
    graph, enrollments = load_graph(conn, ds_id)
    students_map = dataset_repo.load_students_map(conn, ds_id)
    config = config_repo.get_exam_config(conn, ds_id)
    active_rooms = config_repo.load_active_rooms(conn, ds_id)
    fixed_map = {lk.subject_id.upper(): lk.color_id for lk in config.fixed_assignments}
    students_of = group_students_by_subject(enrollments)

    clique, _ = find_max_clique(graph)
    lower_bound = len(clique)

    algorithms: list[tuple[Literal["welsh_powell", "dsatur"], Callable[..., ColoringResult]]] = [
        ("welsh_powell", welsh_powell),
        ("dsatur", dsatur),
    ]
    results: list[BenchmarkResult] = []
    for algo_name, runner in algorithms:
        coloring, median_ms = _measure_coloring_median(runner, graph, fixed_map)
        conflicts = find_coloring_conflicts(graph, coloring.color)
        unassigned = find_unassigned_subjects(graph, coloring.color)
        exceeds_max_slots = coloring.colors_used > config.max_slots or any(
            cid >= config.max_slots for cid in coloring.color.values()
        )
        is_valid = len(conflicts) == 0 and len(unassigned) == 0 and not exceeds_max_slots

        slot_allocs = allocate_rooms(active_rooms, coloring.color, students_of, graph.order)
        peak_rooms = max(
            (len({a.room_id for a in s.allocations if a.room_id is not None}) for s in slot_allocs),
            default=0,
        )
        total_allocations = sum(
            1 for s in slot_allocs for a in s.allocations if a.room_id is not None
        )

        try:
            heavy = find_heavy_students(
                enrollments,
                coloring.color,
                config.start_date,
                config.days_off,
                config.slots_per_day,
                config.max_exams_per_day,
            )
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc
        heavy_students = len({item["mssv"] for item in heavy})

        results.append(
            BenchmarkResult(
                algorithm=algo_name,
                colors_used=coloring.colors_used,
                execution_time_ms=median_ms,
                peak_rooms=peak_rooms,
                total_allocations=total_allocations,
                heavy_students=heavy_students,
                is_valid=is_valid,
            )
        )

    dataset_info = BenchmarkDataset(
        id=ds_id,
        vertices=len(graph.order),
        students=len(students_map),
        edges=len(graph.edge_list()),
        density=round(graph.density(), 4),
    )
    return Benchmark(dataset=dataset_info, lower_bound=lower_bound, results=results)
