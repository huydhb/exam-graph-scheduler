"""F04 – Tô màu DSATUR (Brélaz, 1979), heuristic tham lam.

d_sat(v) = số ca KHÁC NHAU đã xuất hiện ở các môn kề với v (khác bậc: bậc đếm số môn kề, cố định).
Mỗi bước chọn môn chưa tô có d_sat lớn nhất, vì môn đó còn ít ca trống nhất, rồi gán ca nhỏ nhất
không trùng ca của các môn kề.

Quy tắc phá hòa (Quân xác nhận ngày 02/12/2026), kết quả thay đổi theo quy tắc này:
  1. d_sat lớn nhất;
  2. bằng nhau thì bậc trong ĐỒ THỊ BAN ĐẦU lớn nhất;
  3. vẫn bằng thì môn xuất hiện trước trong dữ liệu đầu vào.

DSATUR chỉ cho một cách tô dùng k ca, tức chi(G) <= k; không gọi k là sắc số.
"""

from app.algorithms.coloring_result import (
    ColoringResult,
    check_fixed_assignments,
    fixed_explanation,
    fixed_subjects_in_input_order,
)
from app.algorithms.graph_builder import Graph


def dsatur(
    graph: Graph, fixed: dict[str, int] | None = None, record_steps: bool = True
) -> ColoringResult:
    """Tô màu đồ thị; fixed là {mã môn: color_id} các môn bị khóa ca (F11).

    Đặt record_steps=False khi đo thời gian chạy benchmark (F08) để bỏ chi phí ghi nhật ký.
    """
    fixed = fixed or {}
    check_fixed_assignments(graph, fixed)
    result = ColoringResult(algorithm="dsatur", color={})
    # mau_ke[v] = tập các ca đã có ở môn kề v; d_sat(v) = len(mau_ke[v])
    mau_ke: dict[str, set[int]] = {v: set() for v in graph.order}

    # Bước 2: tiền tô các môn bị khóa theo thứ tự đầu vào (is_fixed = True).
    for v in fixed_subjects_in_input_order(graph, fixed):
        _assign(graph, result, mau_ke, v, fixed[v], True, fixed_explanation(fixed[v]) if record_steps else None)

    # Bước 3: lặp chọn môn có d_sat lớn nhất cho tới khi tô hết.
    while len(result.color) < len(graph.order):
        v, reason = _pick_next(graph, result, mau_ke, record_steps)
        c = _smallest_free_color(mau_ke[v])
        explanation = f"{reason} {_color_reason(graph, result, v, c)}" if record_steps else None
        _assign(graph, result, mau_ke, v, c, False, explanation)
    return result


def _pick_next(
    graph: Graph, result: ColoringResult, mau_ke: dict[str, set[int]], record_steps: bool
) -> tuple[str, str]:
    """Chọn môn chưa tô theo quy tắc phá hòa và trả về (môn, lý do chọn)."""
    if not record_steps:
        v = max(
            (w for w in graph.order if w not in result.color),
            key=lambda w: (len(mau_ke[w]), graph.degree(w), -graph.index[w]),
        )
        return v, ""
    uncolored = [v for v in graph.order if v not in result.color]
    best_dsat = max(len(mau_ke[v]) for v in uncolored)
    ties = [v for v in uncolored if len(mau_ke[v]) == best_dsat]
    best_degree = max(graph.degree(v) for v in ties)
    ties_by_degree = [v for v in ties if graph.degree(v) == best_degree]
    v = ties_by_degree[0]  # uncolored giữ thứ tự đầu vào nên phần tử đầu là môn đứng trước

    if len(ties) == 1:
        reason = f"{v} có d_sat = {best_dsat} lớn nhất."
    elif best_dsat == 0:
        if len(ties_by_degree) == 1:
            reason = f"Mọi môn có d_sat = 0, chọn {v} vì bậc lớn nhất ({best_degree})."
        else:
            reason = (f"Mọi môn có d_sat = 0 và có {len(ties_by_degree)} môn cùng bậc lớn nhất "
                      f"({best_degree}); chọn {v} vì đứng trước trong dữ liệu đầu vào.")
    elif len(ties_by_degree) == 1:
        reason = (f"Có {len(ties)} môn cùng d_sat = {best_dsat}; chọn {v} vì bậc lớn nhất "
                  f"({best_degree}).")
    else:
        reason = (f"Có {len(ties_by_degree)} môn cùng d_sat = {best_dsat} và cùng bậc {best_degree}; "
                  f"chọn {v} vì đứng trước trong dữ liệu đầu vào.")
    return v, reason


def _smallest_free_color(used: set[int]) -> int:
    """Ca nhỏ nhất (0, 1, 2...) chưa bị môn kề chiếm."""
    c = 0
    while c in used:
        c += 1
    return c


def _color_reason(graph: Graph, result: ColoringResult, v: str, c: int) -> str:
    """Giải thích vì sao các ca nhỏ hơn không dùng được và ca được gán."""
    blockers = {}  # ca nhỏ hơn c -> môn kề đầu tiên đang chiếm ca đó
    has_colored_neighbor = False
    for u in graph.neighbors(v):
        if u in result.color:
            has_colored_neighbor = True
            if result.color[u] < c:
                blockers.setdefault(result.color[u], u)
    if not blockers:
        if has_colored_neighbor:
            return f"Ca {c + 1} chưa bị môn kề nào chiếm. Gán Ca {c + 1}."
        return f"Chưa có môn kề nào có ca. Gán Ca {c + 1}."
    items = [f"Ca {k + 1} ({u})" for k, u in sorted(blockers.items())]
    parts = " và ".join(items) if len(items) <= 2 else ", ".join(items)
    taken = ", ".join(f"Ca {k + 1}" for k in sorted(blockers))
    return f"Kề {parts}. {taken} đã bị chiếm nên gán Ca {c + 1}."


def _assign(
    graph: Graph, result: ColoringResult, mau_ke: dict[str, set[int]],
    v: str, color_id: int, is_fixed: bool, explanation: str | None,
) -> None:
    """Ghi một bước (nếu cần), gán ca, rồi cập nhật tập ca kề của các môn kề."""
    if explanation is not None:
        snapshot = {w: len(mau_ke[w]) for w in graph.order if w not in result.color}
        result.steps.append({
            "step": len(result.steps) + 1,
            "algorithm": "dsatur",
            "active_node": v,
            "is_fixed": is_fixed,
            "dsat_value": len(mau_ke[v]),
            "dsat_snapshot": snapshot,
            "assigned_color": color_id,
            "explanation": explanation,
        })
    result.color[v] = color_id
    for u in graph.adj[v]:
        if u not in result.color:
            mau_ke[u].add(color_id)
