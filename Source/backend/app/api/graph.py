"""Router đồ thị xung đột và thành phần liên thông (F02, F03)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_db
from app.schemas.graph import GraphResponse
from app.services import graph_service

router = APIRouter(tags=["Graph"])


@router.get("/graph", response_model=GraphResponse)
def read_graph(
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> GraphResponse:
    return graph_service.get_graph_response(conn, dataset_id=dataset_id, run_id=run_id)
