"""F04 – Tô màu Welsh–Powell (heuristic tham lam).

Ý tưởng: tô môn "khó" (bậc cao) trước; mỗi vòng mở một ca mới và xếp vào đó càng nhiều
môn không xung đột càng tốt.

Quy tắc phá hòa: các môn bằng bậc giữ nguyên thứ tự xuất hiện trong dữ liệu đầu vào
(sắp xếp ổn định). Kết quả thay đổi theo cách phá hòa nên không được đổi quy tắc này.

Welsh–Powell chỉ cho một cách tô dùng k ca, tức chi(G) <= k; không gọi k là sắc số.
"""

from app.algorithms.coloring_result import (
    ColoringResult,
    check_fixed_assignments,
    fixed_explanation,
    fixed_subjects_in_input_order,
)
from app.algorithms.graph_builder import Graph


def welsh_powell(
    graph: Graph, fixed: dict[str, int] | None = None, record_steps: bool = True
) -> ColoringResult:
    """Tô màu đồ thị; fixed là {mã môn: color_id} các môn bị khóa ca (F11).

    Đặt record_steps=False khi đo thời gian chạy benchmark (F08) để bỏ chi phí ghi nhật ký.
    """
    fixed = fixed or {}
    check_fixed_assignments(graph, fixed)
    result = ColoringResult(algorithm="welsh_powell", color={})

    # Bước 1: tiền tô các môn bị khóa, ghi thành các bước đầu tiên (is_fixed = True).
    for v in fixed_subjects_in_input_order(graph, fixed):
        _assign(result, v, fixed[v], True, fixed_explanation(fixed[v]) if record_steps else None)

    # Bước 2: sắp đỉnh theo bậc giảm dần; sorted ổn định nên bằng bậc giữ thứ tự đầu vào.
    by_degree = sorted(graph.order, key=lambda v: -graph.degree(v))

    # Bước 3-4: mỗi vòng c mở ca c và xếp các môn chưa tô không kề môn nào trong ca c.
    c = 0
    while len(result.color) < len(graph.order):
        lop_c = {u for u, color_id in result.color.items() if color_id == c}  # gồm cả môn đã khóa ở ca c
        for v in by_degree:
            if v in result.color or any(u in lop_c for u in graph.adj[v]):
                continue
            explanation = _explain(graph, result, v, c) if record_steps else None
            _assign(result, v, c, False, explanation)
            lop_c.add(v)
        c += 1
    return result


def _assign(result: ColoringResult, v: str, color_id: int, is_fixed: bool, explanation: str | None) -> None:
    result.color[v] = color_id
    if explanation is None:
        return
    result.steps.append({
        "step": len(result.steps) + 1,
        "algorithm": "welsh_powell",
        "active_node": v,
        "is_fixed": is_fixed,
        "dsat_value": None,  # Welsh–Powell không dùng d_sat
        "dsat_snapshot": None,
        "assigned_color": color_id,
        "explanation": explanation,
    })


def _explain(graph: Graph, result: ColoringResult, v: str, c: int) -> str:
    """Giải thích vì sao chọn môn này và vì sao không dùng được các ca nhỏ hơn."""
    text = (f"Vòng Ca {c + 1}: {v} (bậc {graph.degree(v)}) không kề môn nào đã ở Ca {c + 1}, "
            f"nên xếp vào Ca {c + 1}.")
    blockers = {}  # ca nhỏ hơn c -> môn kề đang chiếm ca đó
    for u in graph.neighbors(v):
        if u in result.color and result.color[u] < c:
            blockers.setdefault(result.color[u], u)
    if blockers:
        parts = ", ".join(f"Ca {k + 1} (có {u})" for k, u in sorted(blockers.items()))
        text += f" Các ca nhỏ hơn không dùng được vì môn kề đã chiếm: {parts}."
    return text
