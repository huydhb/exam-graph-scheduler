"""FastAPI entry point của ExamGraph."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.config import router as config_router
from app.api.datasets import router as datasets_router
from app.api.graph import router as graph_router
from app.api.health import router as health_router
from app.api.practice import router as practice_router
from app.api.runs import router as runs_router
from app.api.schedule import router as schedule_router
from app.services.common import DomainValidationError, NotFoundError

app = FastAPI(title="ExamGraph API", version="0.1.0")


@app.exception_handler(NotFoundError)
def handle_not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DomainValidationError)
def handle_domain_validation(_request: Request, exc: DomainValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(health_router, prefix="/api")
app.include_router(datasets_router, prefix="/api")
app.include_router(config_router, prefix="/api")
app.include_router(graph_router, prefix="/api")
app.include_router(runs_router, prefix="/api")
app.include_router(schedule_router, prefix="/api")
app.include_router(practice_router, prefix="/api")
