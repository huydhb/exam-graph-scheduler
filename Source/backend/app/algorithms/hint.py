"""F12 – Gợi ý bước tiếp theo cho người dùng tự xếp lịch thi.

Ưu tiên gỡ xung đột nếu lịch đang có trùng sinh viên; nếu không có xung đột thì thực hiện
đúng một bước DSATUR trên trạng thái lịch đang xếp (không di chuyển các môn đã khóa cố định).
Python thuần, không đọc file, không truy cập CSDL.
"""

from __future__ import annotations

from app.algorithms.graph_builder import Graph


def suggest_next_hint(
    graph: Graph,
    assignment: dict[str, int],
    k: int,
    fixed: dict[str, int] | None = None,
) -> dict:
    """Trả về dict khớp hợp đồng Hint: type, actions, explanation, candidates."""
    if k < 1:
        raise ValueError("Số ca tối đa K phải >= 1.")
    fixed = fixed or {}
    for sid in (*assignment.keys(), *fixed.keys()):
        if sid not in graph.index:
            raise ValueError(f"Môn không tồn tại trong đồ thị: {sid}")
    for sid, cid in assignment.items():
        if not 0 <= cid < k:
            raise ValueError(f"Môn {sid} đang ở Ca {cid + 1}, vượt ngoài phạm vi {k} ca.")
    for sid, cid in fixed.items():
        if not 0 <= cid < k:
            raise ValueError(f"Môn khóa {sid} ở Ca {cid + 1}, vượt ngoài phạm vi {k} ca.")

    conflicts = _find_conflicts(graph, assignment)
    if conflicts:
        return _hint_for_conflict(graph, assignment, k, fixed, conflicts)

    candidates = _rank_unassigned(graph, assignment)
    if not candidates:
        used_count = len(set(assignment.values()))
        return {
            "type": "done",
            "actions": [],
            "explanation": f"Đã xếp xong toàn bộ môn không có xung đột, dùng {used_count} ca.",
            "candidates": [],
        }

    top = candidates[0]
    pick = top["subject_id"]
    top_candidates = candidates[:5]

    if pick in fixed:
        locked = fixed[pick]
        blocked = {assignment[u] for u in graph.adj[pick] if u in assignment}
        free_slot = locked if locked not in blocked else None
        allowed_slots: list[int] = [locked]
    else:
        free_slot = _smallest_valid_slot(graph, assignment, pick, k)
        allowed_slots = list(range(k))

    if free_slot is not None:
        if pick in fixed:
            explanation = (
                f"Nên xếp {pick} (d_sat = {top['dsat']}, bậc {top['degree']}) vào Ca {free_slot + 1} "
                f"theo đúng ca khóa cố định đã thiết lập."
            )
        else:
            explanation = (
                f"Nên xếp {pick} trước vì d_sat = {top['dsat']} (bậc {top['degree']}). "
                f"Ca {free_slot + 1} là ca nhỏ nhất còn trống không trùng các môn kề."
            )
        return {
            "type": "assign",
            "actions": [{"subject_id": pick, "from_color": None, "to_color": free_slot}],
            "explanation": explanation,
            "candidates": top_candidates,
        }

    swap_actions, swap_text = _try_single_blocker_swap(
        graph, assignment, pick, k, fixed, allowed_slots
    )
    if swap_actions:
        return {
            "type": "swap",
            "actions": swap_actions,
            "explanation": swap_text,
            "candidates": top_candidates,
        }

    if pick in fixed:
        need_text = (
            f"Ca khóa cố định Ca {fixed[pick] + 1} của môn {pick} đang bị các môn kề chiếm "
            f"và không đổi chỗ đơn lẻ được. Hãy di chuyển môn kề hoặc tăng K."
        )
    else:
        need_text = (
            f"Môn {pick} đã bị các môn kề chiếm kín cả {k} ca hiện có và không đổi chỗ đơn lẻ được. "
            f"Cần mở thêm Ca {k + 1} (tăng K)."
        )
    return {
        "type": "need_new_slot",
        "actions": [],
        "explanation": need_text,
        "candidates": top_candidates,
    }


def _find_conflicts(graph: Graph, assignment: dict[str, int]) -> list[tuple[str, str, int]]:
    conflicts = [
        (u, v, w)
        for u, v, w in graph.edge_list()
        if u in assignment and v in assignment and assignment[u] == assignment[v]
    ]
    # Ưu tiên cặp xung đột nhiều sinh viên chung nhất.
    return sorted(conflicts, key=lambda item: (-item[2], graph.index[item[0]], graph.index[item[1]]))


def _smallest_valid_slot(
    graph: Graph, assignment: dict[str, int], subject_id: str, k: int, *, exclude: int | None = None
) -> int | None:
    used = {assignment[u] for u in graph.adj[subject_id] if u in assignment}
    for c in range(k):
        if c != exclude and c not in used:
            return c
    return None


def _hint_for_conflict(
    graph: Graph,
    assignment: dict[str, int],
    k: int,
    fixed: dict[str, int],
    conflicts: list[tuple[str, str, int]],
) -> dict:
    u, v, shared = conflicts[0]
    slot_num = assignment[u] + 1
    for candidate in (u, v):
        if candidate in fixed:
            continue
        target = _smallest_valid_slot(graph, assignment, candidate, k, exclude=assignment[candidate])
        if target is not None:
            return {
                "type": "fix_conflict",
                "actions": [{"subject_id": candidate, "from_color": assignment[candidate], "to_color": target}],
                "explanation": (
                    f"{u} và {v} đang cùng ở Ca {slot_num} nhưng có {shared} sinh viên chung. "
                    f"Chuyển {candidate} từ Ca {slot_num} sang Ca {target + 1}."
                ),
                "candidates": [],
            }
    return {
        "type": "fix_conflict",
        "actions": [],
        "explanation": (
            f"{u} và {v} trùng {shared} sinh viên ở Ca {slot_num} nhưng không còn ca hợp lệ trong {k} ca. "
            f"Hãy gỡ môn không khóa về danh sách chờ hoặc tăng K."
        ),
        "candidates": [],
    }


def _rank_unassigned(graph: Graph, assignment: dict[str, int]) -> list[dict]:
    items = []
    for v in graph.order:
        if v in assignment:
            continue
        dsat = len({assignment[u] for u in graph.adj[v] if u in assignment})
        items.append({"subject_id": v, "dsat": dsat, "degree": graph.degree(v)})
    # Đúng quy tắc phá hòa DSATUR đã chốt: d_sat giảm -> bậc ban đầu giảm -> thứ tự đầu vào.
    return sorted(items, key=lambda item: (-item["dsat"], -item["degree"], graph.index[item["subject_id"]]))


def _try_single_blocker_swap(
    graph: Graph,
    assignment: dict[str, int],
    pick: str,
    k: int,
    fixed: dict[str, int],
    allowed_slots: list[int],
) -> tuple[list[dict], str]:
    """Tìm ca s thuộc allowed_slots chỉ bị đúng 1 môn kề Y (không khóa) chặn và Y chuyển sang được ca t < K."""
    for s in allowed_slots:
        blockers = [u for u in graph.neighbors(pick) if assignment.get(u) == s]
        if len(blockers) != 1:
            continue
        blocker = blockers[0]
        if blocker in fixed:
            continue
        alt = _smallest_valid_slot(graph, assignment, blocker, k, exclude=s)
        if alt is not None:
            actions = [
                {"subject_id": blocker, "from_color": s, "to_color": alt},
                {"subject_id": pick, "from_color": None, "to_color": s},
            ]
            text = (
                f"Ca {s + 1} chỉ vướng một môn kề {blocker}. "
                f"Chuyển {blocker} từ Ca {s + 1} sang Ca {alt + 1}, rồi xếp {pick} vào Ca {s + 1}."
            )
            return actions, text
    return [], ""
