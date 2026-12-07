"""Truy vấn và lưu kết quả chạy thuật toán + phân phòng (algorithm_runs, run_assignments, room_allocations, student_seats)."""

from __future__ import annotations

import json
import sqlite3
import uuid

from app.algorithms.room_allocation import SlotAllocation
from app.repositories.db import utc_now_iso


def new_run_id() -> str:
    return f"run-{uuid.uuid4().hex[:8]}"


def save_run(
    conn: sqlite3.Connection,
    *,
    dataset_id: str,
    algorithm: str,
    color: dict[str, int],
    steps: list[dict],
    execution_time_ms: float,
    total_conflicts: int,
    is_valid: bool,
    slot_allocations: list[SlotAllocation],
    run_id: str | None = None,
) -> str:
    """Lưu lần chạy thuật toán, gán ca từng môn, phân phòng và chỗ ngồi sinh viên."""
    rid = run_id or new_run_id()
    colors_used = len(set(color.values()))
    conn.execute(
        "INSERT INTO algorithm_runs "
        "(run_id, dataset_id, algorithm, colors_used, execution_time_ms, total_conflicts, is_valid, steps_json, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            rid,
            dataset_id,
            algorithm,
            colors_used,
            round(execution_time_ms, 4),
            total_conflicts,
            1 if is_valid else 0,
            json.dumps(steps, ensure_ascii=False),
            utc_now_iso(),
        ),
    )
    conn.executemany(
        "INSERT INTO run_assignments (run_id, dataset_id, subject_id, color_id) VALUES (?, ?, ?, ?)",
        [(rid, dataset_id, subject_id, cid) for subject_id, cid in color.items()],
    )
    save_room_allocations(conn, run_id=rid, dataset_id=dataset_id, slot_allocations=slot_allocations)
    return rid


def save_room_allocations(
    conn: sqlite3.Connection,
    *,
    run_id: str,
    dataset_id: str,
    slot_allocations: list[SlotAllocation],
) -> None:
    """Ghi mới bảng room_allocations và student_seats cho một lần chạy."""
    conn.execute("DELETE FROM room_allocations WHERE run_id = ?", (run_id,))
    for slot in slot_allocations:
        for alloc in slot.allocations:
            cur = conn.execute(
                "INSERT INTO room_allocations "
                "(run_id, dataset_id, subject_id, color_id, room_id, student_count) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (run_id, dataset_id, alloc.subject_id, slot.color_id, alloc.room_id, alloc.student_count),
            )
            allocation_id = cur.lastrowid
            if alloc.student_ids:
                conn.executemany(
                    "INSERT INTO student_seats (allocation_id, dataset_id, mssv) VALUES (?, ?, ?)",
                    [(allocation_id, dataset_id, mssv) for mssv in alloc.student_ids],
                )


def get_run_row(conn: sqlite3.Connection, run_id: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM algorithm_runs WHERE run_id = ?", (run_id,)
    ).fetchone()


def get_latest_run_for_dataset(conn: sqlite3.Connection, dataset_id: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM algorithm_runs WHERE dataset_id = ? "
        "ORDER BY created_at DESC, rowid DESC LIMIT 1",
        (dataset_id,),
    ).fetchone()


def load_run_coloring(conn: sqlite3.Connection, run_id: str) -> dict[str, int]:
    rows = conn.execute(
        "SELECT subject_id, color_id FROM run_assignments WHERE run_id = ?", (run_id,)
    ).fetchall()
    return {r["subject_id"]: r["color_id"] for r in rows}


def load_run_allocations(conn: sqlite3.Connection, run_id: str) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT allocation_id, subject_id, color_id, room_id, student_count "
        "FROM room_allocations WHERE run_id = ? ORDER BY color_id ASC, allocation_id ASC",
        (run_id,),
    ).fetchall()


def update_subject_color(
    conn: sqlite3.Connection,
    *,
    run_id: str,
    subject_id: str,
    to_color: int,
    colors_used: int,
    total_conflicts: int,
    is_valid: bool,
) -> None:
    """Cập nhật ca thi mới của một môn và đồng bộ chỉ số tổng hợp của lần chạy."""
    conn.execute(
        "UPDATE run_assignments SET color_id = ? WHERE run_id = ? AND subject_id = ?",
        (to_color, run_id, subject_id),
    )
    conn.execute(
        "UPDATE algorithm_runs SET colors_used = ?, total_conflicts = ?, is_valid = ? WHERE run_id = ?",
        (colors_used, total_conflicts, 1 if is_valid else 0, run_id),
    )


def load_student_exams(
    conn: sqlite3.Connection, *, run_id: str, dataset_id: str, mssv: str
) -> list[sqlite3.Row]:
    """Lấy danh sách môn thi, ca thi và phòng ngồi (nếu có) của một sinh viên trong một lần chạy."""
    return conn.execute(
        "SELECT e.subject_id, COALESCE(s.subject_name, e.subject_id) AS subject_name, "
        "       ra.color_id, alloc.room_id "
        "FROM enrollments AS e "
        "JOIN subjects AS s "
        "  ON s.dataset_id = e.dataset_id AND s.subject_id = e.subject_id "
        "JOIN run_assignments AS ra "
        "  ON ra.run_id = ? AND ra.dataset_id = e.dataset_id AND ra.subject_id = e.subject_id "
        "LEFT JOIN ( "
        "    SELECT ss.mssv, ralloc.subject_id, ralloc.room_id "
        "    FROM student_seats AS ss "
        "    JOIN room_allocations AS ralloc ON ralloc.allocation_id = ss.allocation_id "
        "    WHERE ralloc.run_id = ? AND ss.dataset_id = ? AND ss.mssv = ? "
        ") AS alloc ON alloc.mssv = e.mssv AND alloc.subject_id = e.subject_id "
        "WHERE e.dataset_id = ? AND e.mssv = ? "
        "ORDER BY ra.color_id ASC, e.subject_id ASC",
        (run_id, run_id, dataset_id, mssv, dataset_id, mssv),
    ).fetchall()
