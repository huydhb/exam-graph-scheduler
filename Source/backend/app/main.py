"""FastAPI entry point. Coloring and scheduling modules will be added separately."""

from fastapi import FastAPI
from app.api.health import router as health_router

app = FastAPI(title="ExamGraph API", version="0.1.0")
app.include_router(health_router, prefix="/api")
