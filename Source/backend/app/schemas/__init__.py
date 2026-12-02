"""Hợp đồng JSON dùng chung giữa SQLite, FastAPI và frontend (snake_case).

Mỗi lớp ở đây có interface TypeScript tương ứng trong Source/frontend/src/types/index.ts.
Đổi tên trường ở đây thì phải đổi ở đó và báo nhóm trong Pull Request.
"""

from app.schemas.analysis import (
    Benchmark,
    BenchmarkDataset,
    BenchmarkResult,
    LowerBound,
    RandomOrders,
)
from app.schemas.config import ExamConfig, FixedAssignment, Room, SlotTime
from app.schemas.dataset import (
    Dataset,
    DatasetSummary,
    GenerateRequest,
    ImportIssue,
    ImportResult,
    PreviewRow,
    SampleDataset,
)
from app.schemas.graph import ConflictEdge, GraphMetrics, GraphResponse, SubjectNode
from app.schemas.practice import (
    AssignmentRequest,
    AutoCompleteResult,
    ConflictPair,
    FeasibilityRequest,
    FeasibilityResult,
    Hint,
    HintAction,
    HintCandidate,
    ValidationResult,
)
from app.schemas.run import AlgorithmRun, RunMetrics, RunRequest, StepLog
from app.schemas.schedule import (
    MoveConflict,
    MoveRequest,
    MoveResponse,
    RoomAllocation,
    Schedule,
    ScheduleWarning,
    SlotSchedule,
    StudentExam,
    StudentSchedule,
)

__all__ = [
    "AlgorithmRun", "AssignmentRequest", "AutoCompleteResult", "Benchmark",
    "BenchmarkDataset", "BenchmarkResult", "ConflictEdge", "ConflictPair", "Dataset",
    "DatasetSummary", "ExamConfig", "FeasibilityRequest", "FeasibilityResult",
    "FixedAssignment", "GenerateRequest", "GraphMetrics", "GraphResponse", "Hint",
    "HintAction", "HintCandidate", "ImportIssue", "ImportResult", "LowerBound",
    "MoveConflict", "MoveRequest", "MoveResponse", "PreviewRow", "RandomOrders", "Room",
    "RoomAllocation", "RunMetrics", "RunRequest", "SampleDataset", "Schedule",
    "ScheduleWarning", "SlotSchedule", "SlotTime", "StepLog", "StudentExam",
    "StudentSchedule", "SubjectNode", "ValidationResult",
]
