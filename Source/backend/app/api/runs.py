"""Router chạy thuật toán tô màu, phân tích thứ tự ngẫu nhiên và so sánh benchmark (F04, F07, F08, F14)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_db
from app.schemas.analysis import Benchmark, RandomOrders
from app.schemas.run import AlgorithmRun, RunRequest
from app.services import analysis_service, run_service

router = APIRouter(tags=["Runs"])


@router.post("/runs", response_model=AlgorithmRun)
def create_algorithm_run(
    payload: RunRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> AlgorithmRun:
    return run_service.execute_coloring_run(
        conn, algorithm=payload.algorithm, dataset_id=payload.dataset_id
    )


@router.get("/random-orders", response_model=RandomOrders)
def read_random_orders(
    n: int = Query(default=100, ge=1, le=1000),
    seed: int = Query(default=42),
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> RandomOrders:
    return analysis_service.get_random_orders(conn, n=n, seed=seed, dataset_id=dataset_id)


@router.get("/benchmark", response_model=Benchmark)
def read_benchmark(
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> Benchmark:
    return analysis_service.get_benchmark(conn, dataset_id=dataset_id)
