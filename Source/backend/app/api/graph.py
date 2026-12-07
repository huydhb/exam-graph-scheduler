"""Router đồ thị xung đột, thành phần liên thông và cận dưới clique (F02, F03, F13)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_db
from app.schemas.analysis import LowerBound
from app.schemas.graph import GraphResponse
from app.services import analysis_service, graph_service

router = APIRouter(tags=["Graph"])


@router.get("/graph", response_model=GraphResponse)
def read_graph(
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> GraphResponse:
    return graph_service.get_graph_response(conn, dataset_id=dataset_id, run_id=run_id)


@router.get("/lower-bound", response_model=LowerBound)
def read_lower_bound(
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> LowerBound:
    return analysis_service.get_lower_bound(conn, dataset_id=dataset_id)
