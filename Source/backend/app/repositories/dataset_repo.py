"""Truy vấn và lưu trữ bộ dữ liệu (datasets, subjects, students, enrollments, app_state)."""

from __future__ import annotations

import json
import sqlite3

from app.repositories.db import utc_now_iso
from app.schemas.dataset import Dataset

DEFAULT_SLOT_TIMES = [
    {"start": "07:30", "end": "09:30"},
    {"start": "09:45", "end": "11:45"},
    {"start": "13:30", "end": "15:30"},
]


def dataset_exists(conn: sqlite3.Connection, dataset_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM datasets WHERE dataset_id = ?", (dataset_id,)
    ).fetchone()
    return row is not None


def get_active_state(conn: sqlite3.Connection) -> tuple[str | None, str | None]:
    """Trả về (active_dataset_id, active_run_id) từ dòng duy nhất của app_state."""
    row = conn.execute(
        "SELECT active_dataset_id, active_run_id FROM app_state WHERE id = 1"
    ).fetchone()
    if row is None:
        return None, None
    return row["active_dataset_id"], row["active_run_id"]


def set_active_dataset(conn: sqlite3.Connection, dataset_id: str) -> None:
    """Đặt bộ dữ liệu hiện hành và tự trỏ tới lần chạy mới nhất của bộ đó (nếu có)."""
    latest_run = conn.execute(
        "SELECT run_id FROM algorithm_runs WHERE dataset_id = ? "
        "ORDER BY created_at DESC, rowid DESC LIMIT 1",
        (dataset_id,),
    ).fetchone()
    run_id = latest_run["run_id"] if latest_run else None
    conn.execute(
        "UPDATE app_state SET active_dataset_id = ?, active_run_id = ?, updated_at = ? WHERE id = 1",
        (dataset_id, run_id, utc_now_iso()),
    )


def set_active_run(conn: sqlite3.Connection, dataset_id: str, run_id: str | None) -> None:
    conn.execute(
        "UPDATE app_state SET active_dataset_id = ?, active_run_id = ?, updated_at = ? WHERE id = 1",
        (dataset_id, run_id, utc_now_iso()),
    )


def save_dataset(
    conn: sqlite3.Connection,
    *,
    dataset_id: str,
    name: str,
    source: str,
    subjects: list[tuple[str, str]],
    students: list[tuple[str, str | None]],
    enrollments: list[tuple[str, str]],
    rooms: list[tuple[str, int, str | None]],
    seed: int | None = None,
    max_slots: int = 6,
    inactive_room_ids: set[str] | None = None,
) -> Dataset:
    """Lưu trọn bộ dữ liệu (môn giữ đúng input_order) và khởi tạo thiết lập F11 mặc định."""
    created_at = utc_now_iso()
    inactive = inactive_room_ids or set()
    conn.execute("DELETE FROM datasets WHERE dataset_id = ?", (dataset_id,))
    conn.execute(
        "INSERT INTO datasets (dataset_id, name, source, seed, created_at) VALUES (?, ?, ?, ?, ?)",
        (dataset_id, name, source, seed, created_at),
    )
    conn.executemany(
        "INSERT INTO subjects (dataset_id, subject_id, subject_name, input_order) VALUES (?, ?, ?, ?)",
        [(dataset_id, sid.upper(), sname, idx) for idx, (sid, sname) in enumerate(subjects, start=1)],
    )
    conn.executemany(
        "INSERT INTO students (dataset_id, mssv, full_name) VALUES (?, ?, ?)",
        [(dataset_id, mssv, full_name) for mssv, full_name in students],
    )
    conn.executemany(
        "INSERT INTO enrollments (dataset_id, mssv, subject_id) VALUES (?, ?, ?)",
        [(dataset_id, mssv, sid.upper()) for mssv, sid in enrollments],
    )
    conn.executemany(
        "INSERT INTO rooms (dataset_id, room_id, capacity, building, active) VALUES (?, ?, ?, ?, ?)",
        [(dataset_id, rid, cap, bld, 0 if rid in inactive else 1) for rid, cap, bld in rooms],
    )
    conn.execute(
        "INSERT INTO exam_configs "
        "(dataset_id, start_date, days_off, slots_per_day, slot_times, max_slots, max_exams_per_day) "
        "VALUES (?, '2026-12-14', ?, 3, ?, ?, 2)",
        (dataset_id, json.dumps(["sunday"]), json.dumps(DEFAULT_SLOT_TIMES), max(1, max_slots)),
    )
    return Dataset(
        dataset_id=dataset_id,
        name=name,
        source=source,  # type: ignore[arg-type]
        seed=seed,
        created_at=created_at,
    )


def load_subjects(conn: sqlite3.Connection, dataset_id: str) -> list[tuple[str, str]]:
    """Danh sách (subject_id, subject_name) đúng theo input_order ban đầu."""
    rows = conn.execute(
        "SELECT subject_id, COALESCE(subject_name, subject_id) AS subject_name "
        "FROM subjects WHERE dataset_id = ? ORDER BY input_order ASC",
        (dataset_id,),
    ).fetchall()
    return [(r["subject_id"], r["subject_name"]) for r in rows]


def load_enrollments(conn: sqlite3.Connection, dataset_id: str) -> list[tuple[str, str]]:
    rows = conn.execute(
        "SELECT mssv, subject_id FROM enrollments WHERE dataset_id = ? ORDER BY mssv ASC, subject_id ASC",
        (dataset_id,),
    ).fetchall()
    return [(r["mssv"], r["subject_id"]) for r in rows]


def load_students_map(conn: sqlite3.Connection, dataset_id: str) -> dict[str, str | None]:
    rows = conn.execute(
        "SELECT mssv, full_name FROM students WHERE dataset_id = ?", (dataset_id,)
    ).fetchall()
    return {r["mssv"]: r["full_name"] for r in rows}


def list_sample_rows(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT d.dataset_id, d.name, "
        "  (SELECT COUNT(*) FROM subjects s WHERE s.dataset_id = d.dataset_id) AS subjects, "
        "  (SELECT COUNT(*) FROM students st WHERE st.dataset_id = d.dataset_id) AS students, "
        "  (SELECT COUNT(*) FROM rooms r WHERE r.dataset_id = d.dataset_id) AS rooms "
        "FROM datasets d WHERE d.source = 'sample' ORDER BY d.rowid ASC"
    ).fetchall()


def get_dataset_summary_row(conn: sqlite3.Connection, dataset_id: str) -> sqlite3.Row | None:
    """Trả về thông tin tóm tắt (môn, SV, phòng) của một dataset bất kỳ (mẫu hoặc upload)."""
    return conn.execute(
        "SELECT d.dataset_id, d.name, d.source, "
        "  (SELECT COUNT(*) FROM subjects s WHERE s.dataset_id = d.dataset_id) AS subjects, "
        "  (SELECT COUNT(*) FROM students st WHERE st.dataset_id = d.dataset_id) AS students, "
        "  (SELECT COUNT(*) FROM rooms r WHERE r.dataset_id = d.dataset_id) AS rooms "
        "FROM datasets d WHERE d.dataset_id = ?",
        (dataset_id,),
    ).fetchone()


def prune_inactive_uploads(conn: sqlite3.Connection, *, keep_latest: int = 5) -> int:
    """Giữ lại `keep_latest` bản upload gần nhất và bộ đang kích hoạt; xóa các bản upload mồ côi cũ hơn."""
    active_ds, _ = get_active_state(conn)
    cur = conn.execute(
        "DELETE FROM datasets WHERE source = 'upload' "
        "AND dataset_id != COALESCE(?, '') "
        "AND dataset_id NOT IN ("
        "  SELECT dataset_id FROM datasets WHERE source = 'upload' "
        "  ORDER BY created_at DESC, rowid DESC LIMIT ?"
        ")",
        (active_ds, max(0, keep_latest)),
    )
    return cur.rowcount
