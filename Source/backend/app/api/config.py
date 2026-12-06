"""Router thiết lập kỳ thi (F11)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_db
from app.schemas.config import ExamConfig
from app.services import config_service

router = APIRouter(tags=["Config"])


@router.get("/config", response_model=ExamConfig)
def read_exam_config(
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> ExamConfig:
    return config_service.get_config(conn, dataset_id=dataset_id)


@router.put("/config", response_model=ExamConfig)
def write_exam_config(
    payload: ExamConfig,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> ExamConfig:
    return config_service.update_config(conn, payload, dataset_id=dataset_id)
