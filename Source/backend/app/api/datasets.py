"""Router bộ dữ liệu mẫu và kích hoạt bộ hiện hành (F10; F01 import sẽ nối khi có excel_reader)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from app.api.deps import get_db
from app.schemas.dataset import SampleDataset
from app.services import dataset_service

router = APIRouter(tags=["Datasets"])


@router.get("/datasets/samples", response_model=list[SampleDataset])
def get_sample_datasets(conn: sqlite3.Connection = Depends(get_db)) -> list[SampleDataset]:
    return dataset_service.list_samples(conn)


@router.post("/datasets/{dataset_id}/activate")
def activate_dataset(
    dataset_id: str,
    conn: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    return dataset_service.activate_dataset(conn, dataset_id)
