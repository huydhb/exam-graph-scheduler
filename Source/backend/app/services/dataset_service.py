"""Điều phối bộ dữ liệu mẫu cố định (F10), nhập dữ liệu Excel/CSV (F01) và kích hoạt bộ hiện hành."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from app.io.excel_reader import parse_import_bytes
from app.repositories import config_repo, dataset_repo
from app.repositories.seed_data import ensure_default_datasets
from app.schemas.dataset import ActiveDatasetInfo, ImportResult, SampleDataset
from app.services.common import NotFoundError, load_graph, resolve_dataset_id

SAMPLE_DESCRIPTIONS: dict[str, str] = {
    "small": "10 môn, 100 SV — minh họa từng bước và kiểm tra tay.",
    "medium": "40 môn, 800 SV — quy mô cấp khoa (mật độ ~30%).",
    "large": "150 môn, 3.000 SV — đo hiệu năng và độ mượt đồ thị.",
    "counterexample": "8 môn đồ thị Crown — Welsh–Powell dùng 4 ca, DSATUR dùng 2 ca.",
}


def list_samples(conn: sqlite3.Connection) -> list[SampleDataset]:
    ensure_default_datasets(conn)
    active_ds, _ = dataset_repo.get_active_state(conn)
    samples: list[SampleDataset] = []
    for row in dataset_repo.list_sample_rows(conn):
        ds_id = row["dataset_id"]
        graph, _ = load_graph(conn, ds_id)
        samples.append(
            SampleDataset(
                dataset_id=ds_id,
                name=row["name"],
                subjects=row["subjects"],
                students=row["students"],
                edges=len(graph.edge_list()),
                rooms=row["rooms"],
                description=SAMPLE_DESCRIPTIONS.get(ds_id),
                is_active=(ds_id == active_ds),
            )
        )
    return samples


def get_active_dataset(conn: sqlite3.Connection) -> ActiveDatasetInfo:
    """Trả về thông tin bộ dữ liệu đang kích hoạt trong app_state (bao gồm cả bộ tải lên)."""
    ds_id = resolve_dataset_id(conn, None)
    row = dataset_repo.get_dataset_summary_row(conn, ds_id)
    if row is None:
        raise NotFoundError(f"Không tìm thấy bộ dữ liệu '{ds_id}'.")
    graph, _ = load_graph(conn, ds_id)
    return ActiveDatasetInfo(
        dataset_id=row["dataset_id"],
        name=row["name"],
        source=row["source"],
        subjects=row["subjects"],
        students=row["students"],
        edges=len(graph.edge_list()),
        rooms=row["rooms"],
    )


def activate_dataset(conn: sqlite3.Connection, dataset_id: str) -> dict[str, str]:
    ensure_default_datasets(conn)
    if not dataset_repo.dataset_exists(conn, dataset_id):
        raise NotFoundError(f"Không tìm thấy bộ dữ liệu '{dataset_id}'.")
    dataset_repo.set_active_dataset(conn, dataset_id)
    conn.commit()
    return {"active_dataset_id": dataset_id}


def import_dataset(
    conn: sqlite3.Connection,
    *,
    file_bytes: bytes,
    filename: str,
    rooms_bytes: bytes | None = None,
    rooms_filename: str | None = None,
) -> ImportResult:
    """Đọc, kiểm chứng, làm sạch file Excel/CSV (F01) và lưu tạm vào SQLite nếu hợp lệ.

    Chưa đổi `app_state.active_dataset_id`; người dùng xác nhận qua `POST /api/datasets/{id}/activate`.
    Nếu tải file `.csv` đăng ký không kèm `rooms_file`, tự kế thừa danh sách phòng hiện có từ F11.
    """
    ensure_default_datasets(conn)
    parsed = parse_import_bytes(
        file_bytes,
        filename,
        rooms_bytes=rooms_bytes,
        rooms_filename=rooms_filename,
    )
    if not parsed.result.can_use:
        return parsed.result

    rooms_to_save = list(parsed.rooms)
    inactive_room_ids: set[str] = set()
    if rooms_bytes is None and not rooms_to_save:
        active_ds, _ = dataset_repo.get_active_state(conn)
        if active_ds and dataset_repo.dataset_exists(conn, active_ds):
            existing_cfg = config_repo.get_exam_config(conn, active_ds)
            rooms_to_save = [
                (r.room_id, r.capacity, r.building) for r in existing_cfg.rooms
            ]
            inactive_room_ids = {r.room_id for r in existing_cfg.rooms if not r.active}

    stem = Path(filename).stem.strip()[:60]
    display_name = stem or parsed.result.dataset_id
    default_max_slots = max(6, min(len(parsed.subjects), 36))

    dataset_repo.save_dataset(
        conn,
        dataset_id=parsed.result.dataset_id,
        name=display_name,
        source="upload",
        subjects=parsed.subjects,
        students=parsed.students,
        enrollments=parsed.enrollments,
        rooms=rooms_to_save,
        max_slots=default_max_slots,
        inactive_room_ids=inactive_room_ids,
    )
    dataset_repo.prune_inactive_uploads(conn)
    conn.commit()

    if len(rooms_to_save) != parsed.result.summary.rooms:
        return parsed.result.model_copy(
            update={
                "summary": parsed.result.summary.model_copy(
                    update={"rooms": len(rooms_to_save)}
                )
            }
        )
    return parsed.result
