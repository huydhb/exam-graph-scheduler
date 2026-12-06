"""Truy vấn và lưu thiết lập kỳ thi F11 (exam_configs, rooms, fixed_assignments)."""

from __future__ import annotations

import json
import sqlite3

from app.schemas.config import ExamConfig, FixedAssignment, Room, SlotTime


def get_exam_config(conn: sqlite3.Connection, dataset_id: str) -> ExamConfig:
    cfg = conn.execute(
        "SELECT start_date, days_off, slots_per_day, slot_times, max_slots, max_exams_per_day "
        "FROM exam_configs WHERE dataset_id = ?",
        (dataset_id,),
    ).fetchone()
    if cfg is None:
        raise KeyError(f"Chưa có cấu hình kỳ thi cho bộ dữ liệu '{dataset_id}'.")

    room_rows = conn.execute(
        "SELECT room_id, capacity, building, active FROM rooms "
        "WHERE dataset_id = ? ORDER BY rowid ASC",
        (dataset_id,),
    ).fetchall()
    lock_rows = conn.execute(
        "SELECT subject_id, color_id FROM fixed_assignments "
        "WHERE dataset_id = ? ORDER BY rowid ASC",
        (dataset_id,),
    ).fetchall()

    return ExamConfig(
        start_date=cfg["start_date"],
        days_off=json.loads(cfg["days_off"]),
        slots_per_day=cfg["slots_per_day"],
        slot_times=[SlotTime(**item) for item in json.loads(cfg["slot_times"])],
        max_slots=cfg["max_slots"],
        max_exams_per_day=cfg["max_exams_per_day"],
        rooms=[
            Room(
                room_id=r["room_id"],
                capacity=r["capacity"],
                building=r["building"],
                active=bool(r["active"]),
            )
            for r in room_rows
        ],
        fixed_assignments=[
            FixedAssignment(subject_id=lk["subject_id"], color_id=lk["color_id"])
            for lk in lock_rows
        ],
    )


def save_exam_config(conn: sqlite3.Connection, dataset_id: str, config: ExamConfig) -> ExamConfig:
    """Cập nhật cấu hình kỳ thi, danh sách phòng và khóa ca cho bộ dữ liệu."""
    conn.execute(
        "UPDATE exam_configs SET start_date = ?, days_off = ?, slots_per_day = ?, "
        "slot_times = ?, max_slots = ?, max_exams_per_day = ? WHERE dataset_id = ?",
        (
            config.start_date,
            json.dumps(config.days_off),
            config.slots_per_day,
            json.dumps([s.model_dump() for s in config.slot_times]),
            config.max_slots,
            config.max_exams_per_day,
            dataset_id,
        ),
    )

    # Gỡ liên kết room_id trên các phân phòng cũ trước khi xóa phòng để KHÔNG kích hoạt ON DELETE CASCADE
    # làm mất môn thi và chỗ ngồi sinh viên ở các lần chạy trước đó.
    keep_ids = [r.room_id.strip() for r in config.rooms]
    if keep_ids:
        placeholders = ",".join("?" for _ in keep_ids)
        conn.execute(
            f"UPDATE room_allocations SET room_id = NULL "
            f"WHERE dataset_id = ? AND room_id IS NOT NULL AND room_id NOT IN ({placeholders})",
            [dataset_id, *keep_ids],
        )
        conn.execute(
            f"DELETE FROM rooms WHERE dataset_id = ? AND room_id NOT IN ({placeholders})",
            [dataset_id, *keep_ids],
        )
    else:
        conn.execute(
            "UPDATE room_allocations SET room_id = NULL WHERE dataset_id = ? AND room_id IS NOT NULL",
            (dataset_id,),
        )
        conn.execute("DELETE FROM rooms WHERE dataset_id = ?", (dataset_id,))

    for r in config.rooms:
        rid = r.room_id.strip()
        conn.execute(
            "INSERT INTO rooms (dataset_id, room_id, capacity, building, active) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(dataset_id, room_id) DO UPDATE SET "
            "capacity = excluded.capacity, building = excluded.building, active = excluded.active",
            (dataset_id, rid, r.capacity, r.building, 1 if r.active else 0),
        )

    conn.execute("DELETE FROM fixed_assignments WHERE dataset_id = ?", (dataset_id,))
    conn.executemany(
        "INSERT INTO fixed_assignments (dataset_id, subject_id, color_id) VALUES (?, ?, ?)",
        [(dataset_id, lk.subject_id.upper(), lk.color_id) for lk in config.fixed_assignments],
    )
    return get_exam_config(conn, dataset_id)


def load_active_rooms(conn: sqlite3.Connection, dataset_id: str) -> list[tuple[str, int]]:
    rows = conn.execute(
        "SELECT room_id, capacity FROM rooms WHERE dataset_id = ? AND active = 1 ORDER BY rowid ASC",
        (dataset_id,),
    ).fetchall()
    return [(r["room_id"], r["capacity"]) for r in rows]
