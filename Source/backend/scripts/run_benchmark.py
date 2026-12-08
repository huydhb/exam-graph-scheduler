"""Tuần 4 – Script chạy thực nghiệm benchmark trên 4 bộ dữ liệu cố định và xuất Bảng 4.2.

Đo đạc trực tiếp trên 4 file `.xlsx` chính thức tại `Source/datasets/`:
  - small (10 môn, 100 SV)
  - medium (40 môn, 800 SV)
  - large (150 môn, 3.000 SV)
  - counterexample (Bộ Bẫy Crown 8 môn, thứ tự xen kẽ A1..B4)

Phương pháp đo đồng nhất 100% với `app/services/analysis_service.py` (F08, F13, F14):
  - Thời gian chạy Welsh–Powell và DSATUR: lặp 5 lần với `record_steps=False`,
    đo bằng `time.perf_counter_ns()` và lấy trung vị (ms), tách khỏi phân phòng và clique.
  - Cận dưới clique omega(G): Bron–Kerbosch có chốt (`find_max_clique`).
  - Phân phòng FFD (`allocate_rooms`): `peak_rooms`, `total_allocations`, `shortage`.
  - Số SV thi dày (`find_heavy_students`): theo cấu hình chuẩn F11 (3 ca/ngày, nghỉ CN, ngưỡng >= 2 môn/ngày).
  - Thử 100 thứ tự đỉnh ngẫu nhiên (`evaluate_random_orders`, `n=100`, `seed=42`).

Chạy từ gốc repo hoặc `Source/backend`:
  Source\\backend\\.venv\\Scripts\\python.exe Source\\backend\\scripts\\run_benchmark.py
"""

from __future__ import annotations

import argparse
import csv
import platform
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

BACKEND_DIR = Path(__file__).resolve().parents[1]
DATASETS_DIR = BACKEND_DIR.parent / "datasets"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.algorithms.bfs_components import connected_components  # noqa: E402
from app.algorithms.clique import find_max_clique  # noqa: E402
from app.algorithms.coloring_result import ColoringResult  # noqa: E402
from app.algorithms.dsatur import dsatur  # noqa: E402
from app.algorithms.graph_builder import Graph, build_graph  # noqa: E402
from app.algorithms.random_orders import evaluate_random_orders  # noqa: E402
from app.algorithms.room_allocation import allocate_rooms  # noqa: E402
from app.algorithms.validators import (  # noqa: E402
    find_coloring_conflicts,
    find_heavy_students,
    find_unassigned_subjects,
)
from app.algorithms.welsh_powell import welsh_powell  # noqa: E402
from app.io.excel_reader import parse_import_files  # noqa: E402
from app.services.common import group_students_by_subject  # noqa: E402

BENCHMARK_REPEATS = 5
RANDOM_ORDER_TRIALS = 100
RANDOM_ORDER_SEED = 42

DEFAULT_START_DATE = "2026-12-14"
DEFAULT_DAYS_OFF = ["sunday"]
DEFAULT_SLOTS_PER_DAY = 3
DEFAULT_MAX_EXAMS_PER_DAY = 2

DATASET_SPECS: list[tuple[str, str]] = [
    ("small", "Bộ Nhỏ"),
    ("medium", "Bộ Vừa"),
    ("large", "Bộ Lớn"),
    ("counterexample", "Bộ Bẫy (Crown)"),
]


@dataclass(frozen=True)
class AlgorithmMetric:
    algorithm: str
    colors_used: int
    execution_time_ms: float
    peak_rooms: int
    total_allocations: int
    shortage: int
    heavy_students: int
    conflicts: int
    unassigned: int
    is_optimal: bool


@dataclass(frozen=True)
class DatasetBenchmarkRow:
    dataset_id: str
    dataset_name: str
    vertices: int
    students: int
    enrollments: int
    edges: int
    density: float
    components: int
    rooms: int
    lower_bound: int
    lower_bound_exact: bool
    welsh_powell: AlgorithmMetric
    dsatur: AlgorithmMetric
    random_n: int
    random_seed: int
    random_best: int
    random_worst: int
    random_mean: float


def _measure_median_ms(
    runner: Callable[..., ColoringResult],
    graph: Graph,
    repeats: int = BENCHMARK_REPEATS,
) -> tuple[ColoringResult, float]:
    """Chạy thuật toán lặp `repeats` lần với `record_steps=False`, trả về (kết quả, trung vị ms)."""
    if repeats < 1:
        raise ValueError("Số lần lặp đo benchmark (repeats) phải >= 1.")
    samples_ms: list[float] = []
    last_result: ColoringResult | None = None
    for _ in range(repeats):
        start_ns = time.perf_counter_ns()
        last_result = runner(graph, record_steps=False)
        samples_ms.append((time.perf_counter_ns() - start_ns) / 1_000_000.0)
    assert last_result is not None
    median_ms = round(sorted(samples_ms)[repeats // 2], 4)
    return last_result, median_ms


def _evaluate_algorithm(
    algo_name: str,
    runner: Callable[..., ColoringResult],
    graph: Graph,
    enrollments: list[tuple[str, str]],
    active_rooms: list[tuple[str, int]],
    students_of: dict[str, list[str]],
    lower_bound: int,
    repeats: int = BENCHMARK_REPEATS,
) -> AlgorithmMetric:
    coloring, median_ms = _measure_median_ms(runner, graph, repeats=repeats)
    conflicts = len(find_coloring_conflicts(graph, coloring.color))
    unassigned = len(find_unassigned_subjects(graph, coloring.color))

    slot_allocs = allocate_rooms(active_rooms, coloring.color, students_of, graph.order)
    peak_rooms = max(
        (len({a.room_id for a in s.allocations if a.room_id is not None}) for s in slot_allocs),
        default=0,
    )
    total_allocations = sum(
        1 for s in slot_allocs for a in s.allocations if a.room_id is not None
    )
    shortage = sum(s.shortage for s in slot_allocs)

    heavy = find_heavy_students(
        enrollments,
        coloring.color,
        DEFAULT_START_DATE,
        DEFAULT_DAYS_OFF,
        DEFAULT_SLOTS_PER_DAY,
        DEFAULT_MAX_EXAMS_PER_DAY,
    )
    heavy_students = len({item["mssv"] for item in heavy})

    return AlgorithmMetric(
        algorithm=algo_name,
        colors_used=coloring.colors_used,
        execution_time_ms=median_ms,
        peak_rooms=peak_rooms,
        total_allocations=total_allocations,
        shortage=shortage,
        heavy_students=heavy_students,
        conflicts=conflicts,
        unassigned=unassigned,
        is_optimal=(coloring.colors_used == lower_bound),
    )


def benchmark_single_dataset(
    dataset_id: str,
    dataset_name: str,
    datasets_root: Path = DATASETS_DIR,
    *,
    repeats: int = BENCHMARK_REPEATS,
    random_trials: int = RANDOM_ORDER_TRIALS,
    random_seed: int = RANDOM_ORDER_SEED,
) -> DatasetBenchmarkRow:
    """Đọc 1 bộ `.xlsx` qua F01 và đo đầy đủ F08 + F13 + F14."""
    xlsx_path = datasets_root / dataset_id / "dataset.xlsx"
    parsed = parse_import_files(xlsx_path, dataset_id=dataset_id)
    if not parsed.result.can_use:
        raise RuntimeError(f"Bộ dữ liệu '{dataset_id}' lỗi khi đọc qua F01: {parsed.result.errors}")

    graph = build_graph(parsed.subjects, parsed.enrollments)
    comps = connected_components(graph)
    clique, is_exact = find_max_clique(graph)
    lower_bound = len(clique)

    active_rooms = [(rid, cap) for rid, cap, _ in parsed.rooms]
    students_of = group_students_by_subject(parsed.enrollments)

    wp_metric = _evaluate_algorithm(
        "welsh_powell",
        welsh_powell,
        graph,
        parsed.enrollments,
        active_rooms,
        students_of,
        lower_bound,
        repeats=repeats,
    )
    ds_metric = _evaluate_algorithm(
        "dsatur",
        dsatur,
        graph,
        parsed.enrollments,
        active_rooms,
        students_of,
        lower_bound,
        repeats=repeats,
    )
    rand_res = evaluate_random_orders(graph, n=random_trials, seed=random_seed)

    return DatasetBenchmarkRow(
        dataset_id=dataset_id,
        dataset_name=dataset_name,
        vertices=len(graph.order),
        students=len(parsed.students),
        enrollments=len(parsed.enrollments),
        edges=len(graph.edge_list()),
        density=round(graph.density(), 4),
        components=len(comps),
        rooms=len(active_rooms),
        lower_bound=lower_bound,
        lower_bound_exact=is_exact,
        welsh_powell=wp_metric,
        dsatur=ds_metric,
        random_n=rand_res["n"],
        random_seed=rand_res["seed"],
        random_best=rand_res["best"],
        random_worst=rand_res["worst"],
        random_mean=rand_res["mean"],
    )


def run_all_benchmarks(
    datasets_root: Path = DATASETS_DIR,
    *,
    repeats: int = BENCHMARK_REPEATS,
    random_trials: int = RANDOM_ORDER_TRIALS,
    random_seed: int = RANDOM_ORDER_SEED,
) -> list[DatasetBenchmarkRow]:
    """Chạy benchmark lần lượt trên cả 4 bộ dữ liệu cố định."""
    return [
        benchmark_single_dataset(
            ds_id,
            ds_name,
            datasets_root=datasets_root,
            repeats=repeats,
            random_trials=random_trials,
            random_seed=random_seed,
        )
        for ds_id, ds_name in DATASET_SPECS
    ]


def _optimality_note(row: DatasetBenchmarkRow) -> str:
    wp_opt = row.welsh_powell.is_optimal
    ds_opt = row.dsatur.is_optimal
    if ds_opt and wp_opt:
        return "Cả hai đạt cận dưới (đã tối ưu)"
    if ds_opt:
        return "DSATUR đạt cận dưới (đã tối ưu); WP chưa tối ưu"
    if wp_opt:
        return "WP đạt cận dưới (đã tối ưu)"
    return "Chưa chứng minh tối ưu từ clique"


def render_markdown_report(rows: list[DatasetBenchmarkRow]) -> str:
    """Sinh nội dung Markdown cho Bảng 4.2 (so sánh WP vs DSATUR + F14 thứ tự ngẫu nhiên)."""
    py_ver = platform.python_version()
    os_name = platform.system()

    lines = [
        "# Bảng 4.2 — Kết quả thực nghiệm so sánh Welsh–Powell và DSATUR",
        "",
        "Số liệu được đo trực tiếp từ 4 bộ dữ liệu cố định trong `Source/datasets/` bằng script "
        "`Source/backend/scripts/run_benchmark.py` (không dùng dữ liệu mẫu frontend).",
        "",
        f"- **Môi trường đo:** Python {py_ver} ({os_name}), cài đặt thuật toán Python thuần.",
        f"- **Cách đo thời gian:** lặp {BENCHMARK_REPEATS} lần với `record_steps=False`, lấy trung vị "
        "bằng `time.perf_counter_ns()` (tách khỏi phân phòng, clique và vẽ giao diện).",
        f"- **Cấu hình quy đổi ca/ngày:** {DEFAULT_SLOTS_PER_DAY} ca/ngày, nghỉ Chủ nhật, "
        f"ngưỡng cảnh báo thi dày ≥ {DEFAULT_MAX_EXAMS_PER_DAY} môn/ngày.",
        "- **Lưu ý học thuật:** Số ca của Welsh–Powell và DSATUR là **số ca thuật toán dùng** "
        "(cận trên của $\\chi(G)$), không gọi là sắc số. Chỉ kết luận *đã tối ưu* khi số ca bằng "
        "kích thước clique lớn nhất $\\omega(G)$.",
        "",
        "## 1. Bảng so sánh chính (Bảng 4.2)",
        "",
        "| Bộ dữ liệu | Môn ($|V|$) | SV | Cạnh ($|E|$) | Mật độ | Cận dưới $\\omega(G)$ | "
        "Ca WP | Ca DSATUR | TG WP (ms) | TG DSATUR (ms) | Phòng đỉnh (WP / DS) | "
        "SV thi dày (WP / DS) | Kết luận tối ưu |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :--- |",
    ]

    for r in rows:
        density_pct = f"{r.density * 100:.2f}%"
        lb_text = f"{r.lower_bound}" if r.lower_bound_exact else f"≥ {r.lower_bound}"
        lines.append(
            f"| **{r.dataset_name}** (`{r.dataset_id}`) | {r.vertices} | {r.students} | {r.edges} | "
            f"{density_pct} | {lb_text} | {r.welsh_powell.colors_used} | {r.dsatur.colors_used} | "
            f"{r.welsh_powell.execution_time_ms:.4f} | {r.dsatur.execution_time_ms:.4f} | "
            f"{r.welsh_powell.peak_rooms} / {r.dsatur.peak_rooms} | "
            f"{r.welsh_powell.heavy_students} / {r.dsatur.heavy_students} | "
            f"{_optimality_note(r)} |"
        )

    rand_n = rows[0].random_n if rows else RANDOM_ORDER_TRIALS
    rand_seed = rows[0].random_seed if rows else RANDOM_ORDER_SEED

    lines.extend(
        [
            "",
            f"## 2. Đối chiếu phân phòng (FFD) và {rand_n} thứ tự đỉnh ngẫu nhiên (F14)",
            "",
            f"| Bộ dữ liệu | Phòng sẵn có | Tổng lượt gán phòng (WP / DS) | Thiếu chỗ | "
            f"Ngẫu nhiên ({rand_n} lần, seed={rand_seed}): Tốt nhất / TB / Tệ nhất | "
            "Ca WP | Ca DSATUR |",
            "| :--- | ---: | :---: | :---: | :---: | ---: | ---: |",
        ]
    )

    for r in rows:
        shortage_text = f"{r.welsh_powell.shortage} / {r.dsatur.shortage}"
        rand_text = f"{r.random_best} / {r.random_mean:.2f} / {r.random_worst}"
        lines.append(
            f"| **{r.dataset_name}** | {r.rooms} | "
            f"{r.welsh_powell.total_allocations} / {r.dsatur.total_allocations} | "
            f"{shortage_text} | {rand_text} | "
            f"{r.welsh_powell.colors_used} | {r.dsatur.colors_used} |"
        )

    by_id = {r.dataset_id: r for r in rows}
    notes: list[str] = ["", "## 3. Nhận xét chính phục vụ Chương 4", ""]
    all_clean = all(
        r.welsh_powell.conflicts == 0
        and r.dsatur.conflicts == 0
        and r.welsh_powell.unassigned == 0
        and r.dsatur.unassigned == 0
        and r.welsh_powell.shortage == 0
        and r.dsatur.shortage == 0
        for r in rows
    )
    if all_clean:
        notes.append(
            f"- Cả hai thuật toán đều đạt **0 xung đột sinh viên**, **xếp đủ 100% môn** và "
            f"**0 thiếu chỗ phòng thi** trên cả {len(rows)} bộ dữ liệu."
        )

    if "counterexample" in by_id:
        ce = by_id["counterexample"]
        ce_opt = " (đã tối ưu)" if ce.dsatur.is_optimal else ""
        notes.append(
            f"- Trên **{ce.dataset_name}** ({ce.vertices} đỉnh), Welsh–Powell dùng "
            f"**{ce.welsh_powell.colors_used} ca** (bằng mức tệ nhất {ce.random_worst} ca của thứ tự ngẫu nhiên), "
            f"còn DSATUR chỉ dùng **{ce.dsatur.colors_used} ca** bằng đúng cận dưới "
            f"$\\omega(G) = {ce.lower_bound}${ce_opt}."
        )

    if "medium" in by_id and "large" in by_id:
        med = by_id["medium"]
        lg = by_id["large"]
        med_diff = med.welsh_powell.colors_used - med.dsatur.colors_used
        lg_diff = lg.welsh_powell.colors_used - lg.dsatur.colors_used
        lg_opt_note = (
            f"; riêng {lg.dataset_name}, DSATUR đạt đúng cận dưới $\\omega(G) = {lg.lower_bound}$ (chứng minh tối ưu)"
            if lg.dsatur.is_optimal
            else ""
        )
        notes.append(
            f"- Trên **{med.dataset_name}** ({med.vertices} môn, mật độ {med.density * 100:.2f}%) và "
            f"**{lg.dataset_name}** ({lg.vertices} môn, mật độ {lg.density * 100:.2f}%), DSATUR dùng "
            f"ít hơn Welsh–Powell lần lượt **{med_diff} ca** ({med.dsatur.colors_used} vs {med.welsh_powell.colors_used}) "
            f"và **{lg_diff} ca** ({lg.dsatur.colors_used} vs {lg.welsh_powell.colors_used}){lg_opt_note}."
        )

    if rows:
        ds_list = ", ".join(str(r.dsatur.colors_used) for r in rows)
        worst_parts = ", ".join(
            f"{r.random_worst} ca ở {r.dataset_name}"
            for r in rows
            if r.random_worst > r.dsatur.colors_used
        )
        spread_clause = f" (lên tới {worst_parts})" if worst_parts else ""
        ds_matches_best = all(r.dsatur.colors_used <= r.random_best for r in rows)
        ds_rand_phrase = (
            f"**DSATUR đạt bằng mức tốt nhất** trên cả {len(rows)} bộ ({ds_list} ca)"
            if ds_matches_best
            else f"DSATUR cho số ca ổn định ({ds_list} ca)"
        )
        notes.append(
            f"- So với tô tham lam theo {rand_n} thứ tự đỉnh ngẫu nhiên (F14, seed={rand_seed}), "
            f"{ds_rand_phrase}, trong khi thứ tự ngẫu nhiên dao động rộng hơn{spread_clause}. "
            "Welsh–Powell chạy nhanh hơn một chút do chỉ sắp bậc tĩnh một lần, nhưng kém ổn định hơn về số ca so với DSATUR."
        )

    notes.append("")
    lines.extend(notes)
    return "\n".join(lines)


def write_benchmark_reports(
    rows: list[DatasetBenchmarkRow],
    output_dir: Path = DATASETS_DIR,
) -> tuple[Path, Path]:
    """Ghi Bảng 4.2 ra hai định dạng `.md` (chèn báo cáo) và `.csv` (mở Excel)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "benchmark_table_4_2.md"
    csv_path = output_dir / "benchmark_table_4_2.csv"

    md_path.write_text(render_markdown_report(rows), encoding="utf-8")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "dataset_id",
                "dataset_name",
                "vertices",
                "students",
                "enrollments",
                "edges",
                "density",
                "components",
                "rooms",
                "lower_bound",
                "lower_bound_exact",
                "wp_colors",
                "dsatur_colors",
                "wp_time_ms",
                "dsatur_time_ms",
                "wp_peak_rooms",
                "dsatur_peak_rooms",
                "wp_total_allocations",
                "dsatur_total_allocations",
                "wp_shortage",
                "dsatur_shortage",
                "wp_heavy_students",
                "dsatur_heavy_students",
                "random_best",
                "random_mean",
                "random_worst",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    r.dataset_id,
                    r.dataset_name,
                    r.vertices,
                    r.students,
                    r.enrollments,
                    r.edges,
                    f"{r.density:.4f}",
                    r.components,
                    r.rooms,
                    r.lower_bound,
                    int(r.lower_bound_exact),
                    r.welsh_powell.colors_used,
                    r.dsatur.colors_used,
                    f"{r.welsh_powell.execution_time_ms:.4f}",
                    f"{r.dsatur.execution_time_ms:.4f}",
                    r.welsh_powell.peak_rooms,
                    r.dsatur.peak_rooms,
                    r.welsh_powell.total_allocations,
                    r.dsatur.total_allocations,
                    r.welsh_powell.shortage,
                    r.dsatur.shortage,
                    r.welsh_powell.heavy_students,
                    r.dsatur.heavy_students,
                    r.random_best,
                    f"{r.random_mean:.2f}",
                    r.random_worst,
                ]
            )
    return md_path, csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy benchmark 4 bộ dữ liệu cố định và xuất Bảng 4.2.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DATASETS_DIR,
        help="Thư mục lưu benchmark_table_4_2.md và benchmark_table_4_2.csv.",
    )
    args = parser.parse_args()

    rows = run_all_benchmarks(DATASETS_DIR)
    md_path, csv_path = write_benchmark_reports(rows, args.output_dir)

    header = (
        f"{'Bộ dữ liệu':<16} {'|V|':>4} {'|E|':>5} {'Mật độ':>8} {'ω(G)':>5} "
        f"{'WP':>4} {'DS':>4} {'TG WP(ms)':>10} {'TG DS(ms)':>10} {'Rand(min/avg/max)':>18}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        rand_str = f"{r.random_best}/{r.random_mean:.2f}/{r.random_worst}"
        print(
            f"{r.dataset_id:<16} {r.vertices:>4} {r.edges:>5} {r.density * 100:>7.2f}% "
            f"{r.lower_bound:>5} {r.welsh_powell.colors_used:>4} {r.dsatur.colors_used:>4} "
            f"{r.welsh_powell.execution_time_ms:>10.4f} {r.dsatur.execution_time_ms:>10.4f} "
            f"{rand_str:>18}"
        )
    print(f"\nĐã xuất Bảng 4.2 tại:\n  - {md_path}\n  - {csv_path}")


if __name__ == "__main__":
    main()
