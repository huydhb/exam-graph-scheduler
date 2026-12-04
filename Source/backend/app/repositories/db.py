"""Quản lý kết nối SQLite và khởi tạo 12 bảng từ app/models/schema.sql."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = BACKEND_ROOT / "app" / "models" / "schema.sql"
DEFAULT_DB_PATH = BACKEND_ROOT / "storage" / "examgraph.db"


def utc_now_iso() -> str:
    """Thời điểm hiện tại định dạng ISO 8601 (UTC)."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_db_path() -> Path:
    """Đường dẫn file SQLite; cho phép ghi đè qua EXAMGRAPH_DB_PATH khi chạy kiểm thử."""
    override = os.environ.get("EXAMGRAPH_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


def open_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Mở kết nối SQLite đã bật khóa ngoại và khởi tạo đủ bảng nếu chưa có."""
    target = Path(db_path) if db_path is not None else get_db_path()
    if str(target) != ":memory:":
        target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    init_schema(conn)
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    """Thực thi DDL idempotent và bảo đảm dòng cấu hình app_state(id=1) luôn tồn tại."""
    has_app_state = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'app_state'"
    ).fetchone()
    if not has_app_state:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(
        "INSERT OR IGNORE INTO app_state (id, active_dataset_id, active_run_id, updated_at) "
        "VALUES (1, NULL, NULL, ?)",
        (utc_now_iso(),),
    )
    conn.commit()


@contextmanager
def db_session(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Context manager tự đóng kết nối và commit/rollback an toàn."""
    conn = open_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
