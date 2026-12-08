"""Khởi tạo 4 bộ dữ liệu mẫu cố định (F10) vào SQLite khi cơ sở dữ liệu mới trống.

Ưu tiên đọc trực tiếp 4 file `.xlsx` chính thức tại `Source/datasets/{id}/dataset.xlsx`
(qua `app.io.excel_reader.parse_import_files`) để số liệu trên web khớp 100% với Bảng 4.2
trong báo cáo. Chỉ rơi về bộ sinh dự phòng nếu chạy trong môi trường không có thư mục `Source/datasets/`.
"""

from __future__ import annotations

import functools
import random
import sqlite3
from pathlib import Path

from app.repositories.dataset_repo import (
    dataset_exists,
    get_active_state,
    save_dataset,
    set_active_dataset,
)

OFFICIAL_DATASETS_DIR = Path(__file__).resolve().parents[3] / "datasets"

SAMPLE_SPECS: tuple[tuple[str, str, int, int], ...] = (
    ("small", "Bộ Nhỏ", 6, 42),
    ("medium", "Bộ Vừa", 12, 42),
    ("large", "Bộ Lớn", 30, 42),
    ("counterexample", "Bộ Bẫy (Crown)", 6, 42),
)


@functools.lru_cache(maxsize=8)
def _load_official_xlsx(
    xlsx_path_str: str, dataset_id: str
) -> tuple[
    tuple[tuple[str, str], ...],
    tuple[tuple[str, str | None], ...],
    tuple[tuple[str, str], ...],
    tuple[tuple[str, int, str | None], ...],
]:
    """Đọc và cache nội dung bất biến của file `.xlsx` mẫu để tránh parse lặp lại nhiều lần."""
    from app.io.excel_reader import parse_import_files

    parsed = parse_import_files(Path(xlsx_path_str), dataset_id=dataset_id)
    if not parsed.result.can_use:
        raise RuntimeError(
            f"Bộ dữ liệu mẫu chính thức '{dataset_id}' không hợp lệ: {parsed.result.errors}"
        )
    return (
        tuple(parsed.subjects),
        tuple(parsed.students),
        tuple(parsed.enrollments),
        tuple(parsed.rooms),
    )


def _seed_from_official_xlsx(
    conn: sqlite3.Connection,
    *,
    dataset_id: str,
    name: str,
    max_slots: int,
    seed: int,
) -> bool:
    """Nạp bộ mẫu từ `Source/datasets/{dataset_id}/dataset.xlsx`; trả False nếu file không tồn tại."""
    xlsx_path = OFFICIAL_DATASETS_DIR / dataset_id / "dataset.xlsx"
    if not xlsx_path.is_file():
        return False
    subjects, students, enrollments, rooms = _load_official_xlsx(str(xlsx_path), dataset_id)
    save_dataset(
        conn,
        dataset_id=dataset_id,
        name=name,
        source="sample",
        subjects=list(subjects),
        students=list(students),
        enrollments=list(enrollments),
        rooms=list(rooms),
        seed=seed,
        max_slots=max_slots,
    )
    return True


def ensure_default_datasets(conn: sqlite3.Connection) -> None:
    """Đảm bảo 4 bộ mẫu cố định (small, medium, large, counterexample) luôn sẵn sàng trong SQLite."""
    changed = False
    for ds_id, ds_name, max_slots, seed in SAMPLE_SPECS:
        if dataset_exists(conn, ds_id):
            continue
        if not _seed_from_official_xlsx(
            conn, dataset_id=ds_id, name=ds_name, max_slots=max_slots, seed=seed
        ):
            _seed_fallback(conn, ds_id)
        changed = True

    active_ds, _ = get_active_state(conn)
    if active_ds is None or not dataset_exists(conn, active_ds):
        set_active_dataset(conn, "small")
        changed = True
    if changed:
        conn.commit()


def _seed_fallback(conn: sqlite3.Connection, dataset_id: str) -> None:
    """Bộ sinh dự phòng chỉ dùng khi môi trường triển khai không kèm `Source/datasets/`."""
    if dataset_id == "small":
        _seed_small_fallback(conn)
    elif dataset_id == "medium":
        _seed_clustered_fallback(
            conn, "medium", "Bộ Vừa", n_subjects=40, n_students=800, n_rooms=16, max_slots=12, seed=2026
        )
    elif dataset_id == "large":
        _seed_clustered_fallback(
            conn, "large", "Bộ Lớn", n_subjects=150, n_students=3000, n_rooms=45, max_slots=30, seed=2027
        )
    elif dataset_id == "counterexample":
        _seed_crown_trap_fallback(conn)


def _seed_small_fallback(conn: sqlite3.Connection) -> None:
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


def _seed_clustered_fallback(
    conn: sqlite3.Connection, dataset_id: str, name: str,
    *, n_subjects: int, n_students: int, n_rooms: int, max_slots: int, seed: int,
) -> None:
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


def _seed_crown_trap_fallback(conn: sqlite3.Connection) -> None:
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
