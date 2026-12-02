"""Phân tích và so sánh thuật toán (F08, F13, F14)."""

from pydantic import BaseModel, Field

from app.schemas.run import Algorithm


class LowerBound(BaseModel):
    """GET /api/lower-bound (F13). lower_bound = omega(G), cận dưới số ca."""

    clique: list[str]
    lower_bound: int
    is_exact: bool  # True nếu đã chứng minh được clique lớn nhất
    welsh_powell_colors: int
    dsatur_colors: int
    welsh_powell_optimal: bool  # colors == lower_bound
    dsatur_optimal: bool
    explanation: str


class RandomOrders(BaseModel):
    """GET /api/random-orders?n=100&seed=42 (F14). Khóa histogram là số ca (chuỗi)."""

    n: int
    seed: int
    histogram: dict[str, int]
    best: int
    worst: int
    mean: float
    welsh_powell_colors: int
    dsatur_colors: int


class BenchmarkDataset(BaseModel):
    id: str
    vertices: int
    students: int
    edges: int
    density: float


class BenchmarkResult(BaseModel):
    algorithm: Algorithm
    colors_used: int
    execution_time_ms: float  # thời gian chạy thật, tách khỏi thời gian animation
    peak_rooms: int
    total_allocations: int
    heavy_students: int
    is_valid: bool


class Benchmark(BaseModel):
    """GET /api/benchmark (F08)."""

    dataset: BenchmarkDataset
    lower_bound: int | None = None
    results: list[BenchmarkResult] = Field(default_factory=list)
