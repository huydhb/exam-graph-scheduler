"""Quản lý kết nối SQLite an toàn đa luồng (WAL, khởi tạo một lần theo db_path)."""

from __future__ import annotations

import os
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = BACKEND_ROOT / "app" / "models" / "schema.sql"
DEFAULT_DB_PATH = BACKEND_ROOT / "storage" / "examgraph.db"

_INIT_LOCK = threading.Lock()
_INITIALIZED_PATHS: set[Path] = set()


def utc_now_iso() -> str:
    """Thời điểm hiện tại định dạng ISO 8601 (UTC)."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_db_path() -> Path:
    """Đường dẫn file SQLite; cho phép ghi đè qua EXAMGRAPH_DB_PATH khi chạy kiểm thử."""
    override = os.environ.get("EXAMGRAPH_DB_PATH")
    return Path(override) if override else DEFAULT_DB_PATH


def open_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Mở kết nối SQLite riêng cho từng request (cho phép dùng qua threadpool FastAPI)."""
    target = Path(db_path) if db_path is not None else get_db_path()
    is_memory = str(target) == ":memory:"
    if not is_memory:
        target.parent.mkdir(parents=True, exist_ok=True)
        resolved = target.resolve()
        if resolved not in _INITIALIZED_PATHS or not resolved.exists():
            _initialize_file_db(resolved)

    conn = sqlite3.connect(str(target), timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if is_memory:
        init_schema(conn)
    return conn


def _initialize_file_db(resolved: Path) -> None:
    """Khởi tạo WAL, DDL 12 bảng và dữ liệu mẫu đúng một lần cho mỗi file DB dưới khóa đồng bộ."""
    with _INIT_LOCK:
        if resolved in _INITIALIZED_PATHS and resolved.exists():
            return
        conn = sqlite3.connect(str(resolved), timeout=15.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")
            init_schema(conn)
            from app.repositories.seed_data import ensure_default_datasets

            ensure_default_datasets(conn)
        finally:
            conn.close()
        _INITIALIZED_PATHS.add(resolved)


def init_schema(conn: sqlite3.Connection) -> None:
    """Thực thi DDL idempotent và bảo đảm dòng cấu hình app_state(id=1) tồn tại."""
    has_app_state = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'app_state'"
    ).fetchone()
    if not has_app_state:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.execute("PRAGMA foreign_keys = ON")
    has_row = conn.execute("SELECT 1 FROM app_state WHERE id = 1").fetchone()
    if not has_row:
        conn.execute(
            "INSERT OR IGNORE INTO app_state (id, active_dataset_id, active_run_id, updated_at) "
            "VALUES (1, NULL, NULL, ?)",
            (utc_now_iso(),),
        )
        conn.commit()


@contextmanager
def db_session(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Cung cấp kết nối SQLite; service ghi dữ liệu phải commit tường minh trước khi trả HTTP 200."""
    conn = open_connection(db_path)
    try:
        yield conn
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        if conn.in_transaction:
            conn.rollback()
        conn.close()
