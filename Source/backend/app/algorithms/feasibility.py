"""F12 – Kiểm tra khả năng xếp lịch trong tối đa K ca (3 mức: yes / no / unknown).

Nguyên tắc học thuật (F12 mục 4):
  - Không bao giờ kết luận 'no' (vô nghiệm) chỉ vì thuật toán tham lam DSATUR cần > K ca.
  - Chỉ kết luận 'no' khi: tiền tô đã mâu thuẫn / vượt K, tồn tại clique kích thước > K,
    hoặc quay lui đã duyệt vét cạn toàn bộ không gian nghiệm mà không tìm thấy.
Python thuần, không đọc file, không truy cập CSDL.
"""

from __future__ import annotations

from app.algorithms.clique import find_max_clique
from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import Graph

MAX_BACKTRACK_VERTICES = 30
DEFAULT_STEP_LIMIT = 200_000


def check_k_feasibility(
    graph: Graph,
    k: int,
    *,
    assignment: dict[str, int] | None = None,
    fixed: dict[str, int] | None = None,
    respect_current: bool = False,
    step_limit: int = DEFAULT_STEP_LIMIT,
) -> dict:
    """Trả về dict khớp FeasibilityResult: result ('yes'|'no'|'unknown'), reason, clique, sample_assignment."""
    if k < 1:
        raise ValueError("Số ca tối đa K phải >= 1.")
    assignment = assignment or {}
    fixed = fixed or {}

    # Bước 0: kiểm tra trạng thái tiền tô từ khóa ca (và lịch đang xếp nếu respect_current = True).
    precolored, conflict_pair, bad_reason = _prepare_precoloring(
        graph, k, assignment, fixed, respect_current
    )
    if bad_reason is not None:
        return {
            "result": "no",
            "reason": bad_reason,
            "clique": conflict_pair,
            "sample_assignment": None,
        }

    # Bước 1: chạy DSATUR từ trạng thái tiền tô; nếu mọi môn đạt color_id < K -> ĐƯỢC.
    ds_res = dsatur(graph, fixed=precolored, record_steps=False)
    if all(0 <= c < k for c in ds_res.color.values()):
        return {
            "result": "yes",
            "reason": f"Xếp được trong {k} ca (DSATUR tìm được lịch hợp lệ dùng {ds_res.colors_used} ca).",
            "clique": [],
            "sample_assignment": dict(ds_res.color),
        }

    # Bước 2: tìm clique lớn nhất Q; nếu |Q| > K thì chắc chắn vô nghiệm vì các môn trong Q đôi một trùng SV.
    clique, _ = find_max_clique(graph, step_limit=step_limit)
    if len(clique) > k:
        return {
            "result": "no",
            "reason": (
                f"Không thể xếp trong {k} ca vì {len(clique)} môn ({', '.join(clique)}) "
                f"đôi một trùng sinh viên nên cần ít nhất {len(clique)} ca."
            ),
            "clique": clique,
            "sample_assignment": None,
        }

    # Bước 3: nếu số môn chưa tô <= 30, quay lui có cắt nhánh thử mọi cách tô với K ca {0..K-1}.
    uncolored = [v for v in graph.order if v not in precolored]
    if len(uncolored) <= MAX_BACKTRACK_VERTICES:
        solution, exhausted = _exact_k_coloring(graph, k, precolored, step_limit=step_limit)
        if solution is not None:
            used = len(set(solution.values()))
            return {
                "result": "yes",
                "reason": f"Xếp được trong {k} ca (tìm thấy lịch mẫu hợp lệ dùng {used} ca).",
                "clique": [],
                "sample_assignment": solution,
            }
        if exhausted:
            return {
                "result": "no",
                "reason": f"Đã duyệt hết mọi cách phân ca hợp lệ và chứng minh không thể xếp trong {k} ca.",
                "clique": clique,
                "sample_assignment": None,
            }

    # Bước 4: không đủ cơ sở kết luận trong giới hạn thời gian/bước duyệt.
    return {
        "result": "unknown",
        "reason": (
            f"DSATUR cần {ds_res.colors_used} ca (> {k}) và cận dưới clique mới dừng ở {len(clique)} ca; "
            f"chưa đủ cơ sở kết luận có xếp được trong {k} ca hay không."
        ),
        "clique": clique,
        "sample_assignment": None,
    }


def _prepare_precoloring(
    graph: Graph,
    k: int,
    assignment: dict[str, int],
    fixed: dict[str, int],
    respect_current: bool,
) -> tuple[dict[str, int], list[str], str | None]:
    for sid in (*fixed.keys(), *assignment.keys()):
        if sid not in graph.index:
            raise ValueError(f"Môn không tồn tại trong đồ thị: {sid}")

    precolored = dict(fixed)
    if respect_current:
        for sid, cid in assignment.items():
            if sid in fixed and fixed[sid] != cid:
                return {}, [], f"Môn {sid} đang xếp ở Ca {cid + 1}, trái với khóa cố định Ca {fixed[sid] + 1}."
            precolored[sid] = cid

    for sid, cid in precolored.items():
        if cid < 0 or cid >= k:
            return {}, [], f"Môn {sid} đang gán vào Ca {cid + 1} vượt ngoài phạm vi {k} ca cho phép."

    for u, v, _ in graph.edge_list():
        if u in precolored and v in precolored and precolored[u] == precolored[v]:
            return (
                {},
                [u, v],
                f"Hai môn {u} và {v} có sinh viên chung nhưng đang cùng ở Ca {precolored[u] + 1}.",
            )
    return precolored, [], None


def _exact_k_coloring(
    graph: Graph, k: int, precolored: dict[str, int], *, step_limit: int
) -> tuple[dict[str, int] | None, bool]:
    """Quay lui chọn đỉnh động theo d_sat lớn nhất; trả về (nghiệm_hoặc_None, đã_vét_cạn_hết)."""
    color = dict(precolored)
    has_precolored = len(precolored) > 0
    steps = 0
    hit_limit = False

    def backtrack(max_used: int) -> bool:
        nonlocal steps, hit_limit
        if len(color) == len(graph.order):
            return True
        steps += 1
        if steps > step_limit:
            hit_limit = True
            return False

        # Chọn đỉnh chưa tô có nhiều màu kề nhất (MRV / DSATUR branching) để cắt nhánh sớm nhất.
        uncolored = [w for w in graph.order if w not in color]
        v = max(
            uncolored,
            key=lambda w: (
                len({color[u] for u in graph.adj[w] if u in color}),
                graph.degree(w),
                -graph.index[w],
            ),
        )
        blocked = {color[u] for u in graph.adj[v] if u in color}
        # Khi không có tiền tô, chỉ cần mở tối đa tới màu (max_used + 1) để khử hoán vị màu tương đương.
        upper = k - 1 if has_precolored else min(k - 1, max_used + 1)
        for c in range(upper + 1):
            if c in blocked:
                continue
            color[v] = c
            if backtrack(max(max_used, c)):
                return True
            del color[v]
            if hit_limit:
                return False
        return False

    initial_max = max(precolored.values(), default=-1)
    found = backtrack(initial_max)
    if found:
        return color, True
    return None, not hit_limit
