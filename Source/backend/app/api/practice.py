"""Router tự xếp lịch tương tác (F12): validate, hint, feasibility, auto-complete, save."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_db
from app.schemas.practice import (
    AssignmentRequest,
    AutoCompleteResult,
    FeasibilityRequest,
    FeasibilityResult,
    Hint,
    ValidationResult,
)
from app.schemas.run import AlgorithmRun
from app.services import practice_service

router = APIRouter(tags=["Practice"])


@router.post("/validate", response_model=ValidationResult)
def validate_practice_assignment(
    payload: AssignmentRequest,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> ValidationResult:
    return practice_service.validate_assignment(conn, payload, dataset_id=dataset_id)


@router.post("/hint", response_model=Hint)
def request_practice_hint(
    payload: AssignmentRequest,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> Hint:
    return practice_service.get_hint(conn, payload, dataset_id=dataset_id)


@router.post("/feasibility", response_model=FeasibilityResult)
def check_practice_feasibility(
    payload: FeasibilityRequest,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> FeasibilityResult:
    return practice_service.check_feasibility(conn, payload, dataset_id=dataset_id)


@router.post("/practice/auto-complete", response_model=AutoCompleteResult)
def auto_complete_practice(
    payload: AssignmentRequest,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> AutoCompleteResult:
    return practice_service.auto_complete_practice(conn, payload, dataset_id=dataset_id)


@router.post("/practice/save", response_model=AlgorithmRun)
def save_practice_schedule(
    payload: AssignmentRequest,
    dataset_id: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> AlgorithmRun:
    return practice_service.save_practice_schedule(conn, payload, dataset_id=dataset_id)
