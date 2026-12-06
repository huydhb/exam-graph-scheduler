"""Ngoại lệ nghiệp vụ và hàm tra cứu dataset/run hiện hành dùng chung giữa các service."""

from __future__ import annotations

import sqlite3

from app.algorithms.graph_builder import Graph, build_graph
from app.repositories import dataset_repo, run_repo
from app.repositories.seed_data import ensure_default_datasets


class NotFoundError(LookupError):
    """Tài nguyên yêu cầu (dataset, run, sinh viên) không tồn tại → HTTP 404."""


class DomainValidationError(ValueError):
    """Dữ liệu cấu hình hoặc trạng thái lịch vi phạm ràng buộc nghiệp vụ → HTTP 400."""


def resolve_dataset_id(conn: sqlite3.Connection, dataset_id: str | None = None) -> str:
    """Ưu tiên dataset_id truyền tường minh; nếu bỏ trống lấy active_dataset_id trong app_state."""
    ensure_default_datasets(conn)
    if dataset_id:
        if not dataset_repo.dataset_exists(conn, dataset_id):
            raise NotFoundError(f"Không tìm thấy bộ dữ liệu '{dataset_id}'.")
        return dataset_id

    active_ds, _ = dataset_repo.get_active_state(conn)
    if not active_ds or not dataset_repo.dataset_exists(conn, active_ds):
        raise NotFoundError("Chưa có bộ dữ liệu hiện hành.")
    return active_ds


def resolve_run_row(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> tuple[str, sqlite3.Row | None]:
    """Trả về (dataset_id, dòng algorithm_runs tương ứng hoặc None nếu bộ đó chưa chạy thuật toán)."""
    ensure_default_datasets(conn)
    if run_id:
        row = run_repo.get_run_row(conn, run_id)
        if row is None:
            raise NotFoundError(f"Không tìm thấy lần chạy '{run_id}'.")
        if dataset_id and row["dataset_id"] != dataset_id:
            raise DomainValidationError(
                f"Lần chạy '{run_id}' không thuộc bộ dữ liệu '{dataset_id}'."
            )
        return row["dataset_id"], row

    ds_id = resolve_dataset_id(conn, dataset_id)
    active_ds, active_run_id = dataset_repo.get_active_state(conn)
    if active_ds == ds_id and active_run_id:
        row = run_repo.get_run_row(conn, active_run_id)
        if row is not None and row["dataset_id"] == ds_id:
            return ds_id, row
    return ds_id, run_repo.get_latest_run_for_dataset(conn, ds_id)


def load_graph(conn: sqlite3.Connection, dataset_id: str) -> tuple[Graph, list[tuple[str, str]]]:
    """Đọc môn + đăng ký từ SQLite và dựng đối tượng Graph (F02)."""
    subjects = dataset_repo.load_subjects(conn, dataset_id)
    enrollments = dataset_repo.load_enrollments(conn, dataset_id)
    return build_graph(subjects, enrollments), enrollments


def group_students_by_subject(enrollments: list[tuple[str, str]]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for mssv, subject_id in enrollments:
        grouped.setdefault(subject_id, []).append(mssv)
    return grouped
