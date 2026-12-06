"""Khởi tạo các bộ dữ liệu mẫu cố định (F10) vào SQLite khi cơ sở dữ liệu mới trống.

Tất cả MSSV và họ tên đều là dữ liệu giả lập có seed cố định để lặp lại kết quả.
Khi Source/datasets/ có file Excel chính thức của Hiếu, dữ liệu sẽ được nạp từ đó.
"""

from __future__ import annotations

import random
import sqlite3

from app.repositories.dataset_repo import dataset_exists, get_active_state, save_dataset, set_active_dataset


def ensure_default_datasets(conn: sqlite3.Connection) -> None:
    """Đảm bảo 4 bộ mẫu cố định (small, medium, large, counterexample) luôn sẵn sàng trong SQLite."""
    changed = False
    if not dataset_exists(conn, "small"):
        _seed_small(conn)
        changed = True
    if not dataset_exists(conn, "medium"):
        _seed_clustered(conn, "medium", "Bộ Vừa", n_subjects=40, n_students=800, n_rooms=16, max_slots=12, seed=2026)
        changed = True
    if not dataset_exists(conn, "large"):
        _seed_clustered(conn, "large", "Bộ Lớn", n_subjects=150, n_students=3000, n_rooms=45, max_slots=24, seed=2027)
        changed = True
    if not dataset_exists(conn, "counterexample"):
        _seed_crown_trap(conn)
        changed = True

    active_ds, _ = get_active_state(conn)
    if active_ds is None or not dataset_exists(conn, active_ds):
        set_active_dataset(conn, "small")
        changed = True
    if changed:
        conn.commit()


def _seed_small(conn: sqlite3.Connection) -> None:
    rng = random.Random(101)
    subjects = [
        ("M01", "Lý thuyết đồ thị"), ("M02", "Cơ sở dữ liệu"), ("M03", "Cấu trúc dữ liệu"),
        ("M04", "Lập trình hướng đối tượng"), ("M05", "Toán rời rạc"), ("M06", "Xác suất thống kê"),
        ("M07", "Mạng máy tính"), ("M08", "Hệ điều hành"), ("M09", "Công nghệ phần mềm"),
        ("M10", "Trí tuệ nhân tạo"),
    ]
    ids = [s[0] for s in subjects]
    clusters = [ids[:4], ids[3:7], ids[6:]]
    students = [(f"SV{i:04d}", f"Sinh viên {i:04d}") for i in range(1, 101)]
    enrollments = [
        (mssv, sid)
        for mssv, _ in students
        for sid in sorted(rng.sample(rng.choice(clusters), rng.randint(2, 3)))
    ]
    rooms = [
        ("A101", 60, "A"), ("A102", 50, "A"), ("A103", 50, "A"),
        ("B201", 45, "B"), ("B202", 40, "B"), ("B203", 40, "B"),
    ]
    save_dataset(
        conn, dataset_id="small", name="Bộ Nhỏ", source="sample",
        subjects=subjects, students=students, enrollments=enrollments,
        rooms=rooms, seed=101, max_slots=6,
    )


def _seed_clustered(
    conn: sqlite3.Connection, dataset_id: str, name: str,
    *, n_subjects: int, n_students: int, n_rooms: int, max_slots: int, seed: int,
) -> None:
    """Sinh dữ liệu chia theo khoa + môn đại cương dùng chung theo đúng mô tả F10."""
    rng = random.Random(seed)
    subjects = [(f"M{i:03d}", f"Học phần {i:03d}") for i in range(1, n_subjects + 1)]
    ids = [s[0] for s in subjects]
    general = ids[: max(2, n_subjects // 15)]
    dept_pool = ids[len(general):]
    n_depts = 6 if n_subjects <= 50 else 10
    depts = [dept_pool[i::n_depts] for i in range(n_depts)]

    students = [(f"SV{i:05d}", f"Sinh viên {i:05d}") for i in range(1, n_students + 1)]
    enrollments: list[tuple[str, str]] = []
    p_general = 0.22 if n_subjects <= 50 else 0.35
    p_cross = 0.04 if n_subjects <= 50 else 0.12
    for mssv, _ in students:
        dept = rng.choice(depts)
        picked = set(rng.sample(dept, min(len(dept), rng.randint(2, 3))))
        if rng.random() < p_general:
            picked.add(rng.choice(general))
        if rng.random() < p_cross:
            other = rng.choice(dept_pool)
            picked.add(other)
        for sid in sorted(picked):
            enrollments.append((mssv, sid))

    rooms = [(f"P{i:03d}", 60 + (i % 3) * 20, f"Tòa {chr(65 + i % 4)}") for i in range(1, n_rooms + 1)]
    save_dataset(
        conn, dataset_id=dataset_id, name=name, source="sample",
        subjects=subjects, students=students, enrollments=enrollments,
        rooms=rooms, seed=seed, max_slots=max_slots,
    )


def _seed_crown_trap(conn: sqlite3.Connection) -> None:
    """Bộ Bẫy (F10): đồ thị Crown 8 đỉnh xếp xen kẽ A1, B1, A2, B2, A3, B3, A4, B4.
    Welsh–Powell dùng 4 ca, DSATUR dùng 2 ca."""
    order = [f"{side}{i}" for i in range(1, 5) for side in ("A", "B")]
    subjects = [(sid, f"Môn {sid}") for sid in order]
    students: list[tuple[str, str | None]] = []
    enrollments: list[tuple[str, str]] = []
    idx = 0
    for i in range(1, 5):
        for j in range(1, 5):
            if i == j:
                continue
            for _ in range(5):
                idx += 1
                mssv = f"SVB{idx:03d}"
                students.append((mssv, f"Sinh viên {idx:03d}"))
                enrollments.append((mssv, f"A{i}"))
                enrollments.append((mssv, f"B{j}"))
    rooms = [("C101", 40, "C"), ("C102", 40, "C"), ("C103", 40, "C"), ("C104", 40, "C")]
    save_dataset(
        conn, dataset_id="counterexample", name="Bộ Bẫy (Crown)", source="sample",
        subjects=subjects, students=students, enrollments=enrollments,
        rooms=rooms, seed=42, max_slots=6,
    )
