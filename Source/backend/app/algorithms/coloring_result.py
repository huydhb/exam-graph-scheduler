"""Kết quả chung của hai thuật toán tô màu và bước kiểm tra khóa ca (F11)."""

from dataclasses import dataclass, field

from app.algorithms.graph_builder import Graph


@dataclass
class ColoringResult:
    """color_id 0, 1, 2... tương ứng Ca 1, Ca 2, Ca 3...

    steps là danh sách dict theo hợp đồng StepLog: step, algorithm, active_node,
    is_fixed, dsat_value, dsat_snapshot, assigned_color, explanation.
    colors_used là "số ca thuật toán dùng" (cận trên của sắc số), không gọi là sắc số.
    """

    algorithm: str
    color: dict[str, int]
    steps: list[dict] = field(default_factory=list)

    @property
    def colors_used(self) -> int:
        # Đếm số ca thực sự có môn, không đếm ca trống ở giữa (xem F04 mục 5).
        return len(set(self.color.values()))


def check_fixed_assignments(graph: Graph, fixed: dict[str, int]) -> None:
    """Báo lỗi cấu hình nếu môn khóa không tồn tại, ca âm, hoặc hai môn kề nhau bị khóa cùng ca."""
    for subject_id, color_id in fixed.items():
        if subject_id not in graph.index:
            raise ValueError(f"Môn bị khóa không có trong dữ liệu: {subject_id}")
        if color_id < 0:
            raise ValueError(f"Ca khóa của môn {subject_id} phải >= 0.")
    for u, v, _ in graph.edge_list():
        if u in fixed and v in fixed and fixed[u] == fixed[v]:
            raise ValueError(
                f"Hai môn {u} và {v} có sinh viên chung nhưng cùng bị khóa vào Ca {fixed[u] + 1}."
            )


def fixed_subjects_in_input_order(graph: Graph, fixed: dict[str, int]) -> list[str]:
    """Các môn bị khóa theo thứ tự đầu vào (được tiền tô tuần tự trước khi chạy thuật toán)."""
    return [v for v in graph.order if v in fixed]


def fixed_explanation(color_id: int) -> str:
    return f"Môn bị khóa cố định vào Ca {color_id + 1} theo thiết lập kỳ thi."
