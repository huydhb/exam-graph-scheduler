"""Router xem thời khóa biểu, phân phòng lại, kéo đổi ca, tra cứu MSSV và xuất Excel (F05, F09, F15)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.api.deps import get_db
from app.io.excel_writer import export_schedule_from_db
from app.schemas.schedule import MoveRequest, MoveResponse, Schedule, StudentSchedule
from app.services import schedule_service

router = APIRouter(tags=["Schedule"])


@router.get("/schedule", response_model=Schedule)
def read_schedule(
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> Schedule:
    return schedule_service.get_schedule(conn, dataset_id=dataset_id, run_id=run_id)


@router.post("/schedule/allocate-rooms", response_model=Schedule)
def allocate_schedule_rooms(
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> Schedule:
    return schedule_service.reallocate_rooms(conn, dataset_id=dataset_id, run_id=run_id)


@router.post("/schedule/move", response_model=MoveResponse)
def move_schedule_subject(
    payload: MoveRequest,
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> MoveResponse:
    return schedule_service.move_subject(conn, payload, dataset_id=dataset_id, run_id=run_id)


@router.get("/students/{mssv}/schedule", response_model=StudentSchedule)
def read_student_schedule(
    mssv: str,
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> StudentSchedule:
    return schedule_service.get_student_schedule(conn, mssv, dataset_id=dataset_id, run_id=run_id)


@router.get("/export/excel")
def export_schedule_excel(
    dataset_id: str | None = Query(default=None),
    run_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> Response:
    exported = export_schedule_from_db(conn, dataset_id=dataset_id, run_id=run_id)
    return Response(
        content=exported.content,
        media_type=exported.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{exported.filename}"',
            "X-Subject-Count": str(exported.subject_count),
        },
    )
