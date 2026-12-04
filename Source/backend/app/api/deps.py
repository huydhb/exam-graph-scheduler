"""Dependency cung cấp kết nối SQLite cho từng HTTP request FastAPI."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator

from app.repositories.db import db_session


def get_db() -> Iterator[sqlite3.Connection]:
    with db_session() as conn:
        yield conn
