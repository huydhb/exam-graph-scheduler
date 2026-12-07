"""F13 – Tìm clique lớn nhất bằng Bron–Kerbosch có chốt (pivot) để xác lập cận dưới số ca.

Các môn trong một clique đôi một trùng sinh viên nên buộc phải thi ở các ca khác nhau,
suy ra omega(G) <= chi(G) <= k (k là số ca thuật toán dùng).
Khi k == omega(G), chứng minh được lịch đã dùng số ca tối ưu.
Python thuần (set, list, dict), không dùng thư viện đồ thị.
"""

from __future__ import annotations

from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import Graph
from app.algorithms.welsh_powell import welsh_powell


def find_max_clique(graph: Graph, step_limit: int = 200_000) -> tuple[list[str], bool]:
    """Trả về (clique_theo_thứ_tự_đầu_vào, is_exact).

    Nếu vượt quá step_limit bước đệ quy thì dừng sớm và trả clique lớn nhất tìm được
    tới thời điểm đó (vẫn là cận dưới hợp lệ của chi(G), nhưng is_exact = False).
    """
    if not graph.order:
        return [], True

    adj_sets = {v: set(graph.adj[v]) for v in graph.order}
    best: set[str] = {graph.order[0]}  # một đỉnh luôn là clique hợp lệ kích thước 1
    calls = 0
    hit_limit = False

    def bk(current: set[str], candidates: set[str], excluded: set[str]) -> None:
        nonlocal best, calls, hit_limit
        if hit_limit:
            return
        calls += 1
        if calls > step_limit:
            hit_limit = True
            return
        if not candidates and not excluded:
            if len(current) > len(best):
                best = set(current)
            return
        # Cắt nhánh: dù lấy hết toàn bộ đỉnh ứng viên cũng không vượt được best hiện tại.
        if len(current) + len(candidates) <= len(best):
            return

        # Chọn đỉnh chốt u trong P ∪ X có nhiều đỉnh kề trong P nhất (hòa thì theo thứ tự đầu vào).
        pivot_pool = sorted(candidates | excluded, key=graph.index.__getitem__)
        pivot = max(pivot_pool, key=lambda u: (len(candidates & adj_sets[u]), -graph.index[u]))
        branch_nodes = sorted(candidates - adj_sets[pivot], key=graph.index.__getitem__)

        for v in branch_nodes:
            neighbors_v = adj_sets[v]
            bk(current | {v}, candidates & neighbors_v, excluded & neighbors_v)
            candidates.remove(v)
            excluded.add(v)
            if hit_limit:
                return

    bk(set(), set(graph.order), set())
    ordered_clique = sorted(best, key=graph.index.__getitem__)
    return ordered_clique, not hit_limit


def analyze_lower_bound(graph: Graph, step_limit: int = 200_000) -> dict:
    """Tính cận dưới clique omega(G) và đối chiếu với số ca Welsh–Powell, DSATUR (F13)."""
    clique, is_exact = find_max_clique(graph, step_limit=step_limit)
    lower_bound = len(clique)
    wp_colors = welsh_powell(graph, record_steps=False).colors_used
    ds_colors = dsatur(graph, record_steps=False).colors_used

    wp_optimal = wp_colors == lower_bound
    ds_optimal = ds_colors == lower_bound

    if lower_bound == 0:
        explanation = "Đồ thị rỗng nên không cần ca thi nào."
    elif lower_bound == 1 and ds_optimal and wp_optimal:
        explanation = "Không có cặp môn nào trùng sinh viên; chỉ cần 1 ca là tối ưu."
    else:
        explanation = (
            f"Cần ít nhất {lower_bound} ca vì {lower_bound} môn ({', '.join(clique)}) "
            f"đôi một trùng sinh viên."
        )
        if ds_optimal and wp_optimal:
            explanation += f" Cả DSATUR và Welsh–Powell đều dùng {ds_colors} ca nên đã tối ưu."
        elif ds_optimal:
            explanation += (
                f" DSATUR dùng {ds_colors} ca nên đã tối ưu; "
                f"Welsh–Powell dùng {wp_colors} ca."
            )
        elif wp_optimal:
            explanation += f" Welsh–Powell dùng {wp_colors} ca nên đã tối ưu."
        else:
            explanation += (
                f" DSATUR dùng {ds_colors} ca, Welsh–Powell dùng {wp_colors} ca "
                f"(chưa chứng minh được là tối ưu từ cận dưới clique)."
            )

    return {
        "clique": clique,
        "lower_bound": lower_bound,
        "is_exact": is_exact,
        "welsh_powell_colors": wp_colors,
        "dsatur_colors": ds_colors,
        "welsh_powell_optimal": wp_optimal,
        "dsatur_optimal": ds_optimal,
        "explanation": explanation,
    }
