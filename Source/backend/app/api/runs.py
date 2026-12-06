"""Router chạy thuật toán tô màu và trả nhật ký từng bước (F04, F07)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from app.api.deps import get_db
from app.schemas.run import AlgorithmRun, RunRequest
from app.services import run_service

router = APIRouter(tags=["Runs"])


@router.post("/runs", response_model=AlgorithmRun)
def create_algorithm_run(
    payload: RunRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> AlgorithmRun:
    return run_service.execute_coloring_run(
        conn, algorithm=payload.algorithm, dataset_id=payload.dataset_id
    )
