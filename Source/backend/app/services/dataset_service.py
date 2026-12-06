"""Điều phối danh sách bộ dữ liệu mẫu cố định và kích hoạt bộ hiện hành (F10)."""

from __future__ import annotations

import sqlite3

from app.repositories import dataset_repo
from app.repositories.seed_data import ensure_default_datasets
from app.schemas.dataset import SampleDataset
from app.services.common import NotFoundError, load_graph

SAMPLE_DESCRIPTIONS: dict[str, str] = {
    "small": "10 môn, ~100 SV — minh họa từng bước và kiểm tra tay.",
    "medium": "40 môn, ~800 SV — quy mô cấp khoa.",
    "large": "150 môn, ~3.000 SV — đo hiệu năng và độ mượt đồ thị.",
    "counterexample": "8 môn đồ thị Crown — Welsh–Powell dùng 4 ca, DSATUR dùng 2 ca.",
}


def list_samples(conn: sqlite3.Connection) -> list[SampleDataset]:
    ensure_default_datasets(conn)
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
            )
        )
    return samples


def activate_dataset(conn: sqlite3.Connection, dataset_id: str) -> dict[str, str]:
    ensure_default_datasets(conn)
    if not dataset_repo.dataset_exists(conn, dataset_id):
        raise NotFoundError(f"Không tìm thấy bộ dữ liệu '{dataset_id}'.")
    dataset_repo.set_active_dataset(conn, dataset_id)
    conn.commit()
    return {"active_dataset_id": dataset_id}
