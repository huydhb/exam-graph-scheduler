"""Router bộ dữ liệu mẫu (F10), nhập dữ liệu Excel/CSV (F01) và kích hoạt bộ hiện hành."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, File, UploadFile
from starlette.concurrency import run_in_threadpool

from app.api.deps import get_db
from app.io.excel_reader import MAX_IMPORT_FILE_BYTES
from app.schemas.dataset import ActiveDatasetInfo, ImportResult, SampleDataset
from app.services import dataset_service

router = APIRouter(tags=["Datasets"])


@router.get("/datasets/samples", response_model=list[SampleDataset])
def get_sample_datasets(conn: sqlite3.Connection = Depends(get_db)) -> list[SampleDataset]:
    return dataset_service.list_samples(conn)


@router.get("/datasets/active", response_model=ActiveDatasetInfo)
def get_active_dataset(conn: sqlite3.Connection = Depends(get_db)) -> ActiveDatasetInfo:
    return dataset_service.get_active_dataset(conn)


@router.post("/datasets/import", response_model=ImportResult)
async def import_dataset_files(
    file: UploadFile = File(...),
    rooms_file: UploadFile | None = File(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> ImportResult:
    # Đọc tối đa MAX_IMPORT_FILE_BYTES + 1 byte để tránh tốn bộ nhớ khi file vượt giới hạn 5 MB.
    read_limit = MAX_IMPORT_FILE_BYTES + 1
    try:
        main_bytes = await file.read(read_limit)
        rooms_bytes: bytes | None = None
        rooms_filename: str | None = None
        if rooms_file is not None:
            rooms_bytes = await rooms_file.read(read_limit)
            rooms_filename = rooms_file.filename or "phong.csv"
    finally:
        await file.close()
        if rooms_file is not None:
            await rooms_file.close()

    return await run_in_threadpool(
        dataset_service.import_dataset,
        conn,
        file_bytes=main_bytes,
        filename=file.filename or "dang_ky.xlsx",
        rooms_bytes=rooms_bytes,
        rooms_filename=rooms_filename,
    )


@router.post("/datasets/{dataset_id}/activate")
def activate_dataset(
    dataset_id: str,
    conn: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    return dataset_service.activate_dataset(conn, dataset_id)
