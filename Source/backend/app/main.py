"""FastAPI entry point của ExamGraph."""

from __future__ import annotations

import os
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.config import router as config_router
from app.api.datasets import router as datasets_router
from app.api.graph import router as graph_router
from app.api.health import router as health_router
from app.api.practice import router as practice_router
from app.api.runs import router as runs_router
from app.api.schedule import router as schedule_router
from app.services.common import DomainValidationError, NotFoundError

ALLOWED_CORS_METHODS = ["GET", "POST", "PUT", "OPTIONS"]
ALLOWED_CORS_HEADERS = ["Content-Type"]
EXPOSED_CORS_HEADERS = ["Content-Disposition", "X-Subject-Count"]


def parse_cors_origins(raw: str | None) -> list[str]:
    """Phân tách và kiểm tra chặt danh sách origin hợp lệ từ EXAMGRAPH_CORS_ORIGINS.

    Theo file 06 mục 6: không bao giờ mở wildcard `*`; chỉ chấp nhận origin đúng chuẩn
    `scheme://host[:port]` (http/https, không chứa `*`, không có user/pass, không có path/query/fragment),
    chuẩn hóa chữ thường `scheme://netloc`.
    """
    if not raw:
        return []
    origins: list[str] = []
    seen: set[str] = set()
    for part in raw.split(","):
        candidate = part.strip()
        if not candidate or "*" in candidate or "?" in candidate or "#" in candidate:
            continue
        parsed = urlsplit(candidate)
        scheme = parsed.scheme.lower()
        if scheme not in ("http", "https"):
            continue
        if not parsed.netloc or not parsed.hostname or "@" in parsed.netloc:
            continue
        if parsed.username is not None or parsed.password is not None:
            continue
        if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
            continue
        try:
            _ = parsed.port
        except ValueError:
            continue

        origin = f"{scheme}://{parsed.netloc.lower()}"
        if origin not in seen:
            seen.add(origin)
            origins.append(origin)
    return origins


def create_app(cors_origins: list[str] | None = None) -> FastAPI:
    """Khởi tạo ứng dụng FastAPI; chỉ bật CORS khi có danh sách origin triển khai tường minh."""
    application = FastAPI(title="ExamGraph API", version="0.1.0")

    origins = (
        parse_cors_origins(",".join(cors_origins))
        if cors_origins is not None
        else parse_cors_origins(os.environ.get("EXAMGRAPH_CORS_ORIGINS"))
    )
    if origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=False,
            allow_methods=ALLOWED_CORS_METHODS,
            allow_headers=ALLOWED_CORS_HEADERS,
            expose_headers=EXPOSED_CORS_HEADERS,
        )

    @application.exception_handler(NotFoundError)
    def handle_not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @application.exception_handler(DomainValidationError)
    def handle_domain_validation(_request: Request, exc: DomainValidationError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    application.include_router(health_router, prefix="/api")
    application.include_router(datasets_router, prefix="/api")
    application.include_router(config_router, prefix="/api")
    application.include_router(graph_router, prefix="/api")
    application.include_router(runs_router, prefix="/api")
    application.include_router(schedule_router, prefix="/api")
    application.include_router(practice_router, prefix="/api")
    return application


app = create_app()
