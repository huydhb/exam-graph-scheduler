"""Dữ liệu và hàm kiểm tra dùng chung cho test thuật toán đồ thị (không phải test case)."""

import random

from app.algorithms.graph_builder import Graph, build_graph


def example_graph() -> Graph:
    """Ví dụ nhỏ ở F02/F04: SV1 {A,B}, SV2 {A,C}, SV3 {B,C}, SV4 {C,D}.
    Cạnh A-B, A-C, B-C, C-D; bậc A=2, B=2, C=3, D=1."""
    subjects = [("A", "Môn A"), ("B", "Môn B"), ("C", "Môn C"), ("D", "Môn D")]
    enrollments = [("SV1", "A"), ("SV1", "B"), ("SV2", "A"), ("SV2", "C"),
                   ("SV3", "B"), ("SV3", "C"), ("SV4", "C"), ("SV4", "D")]
    return build_graph(subjects, enrollments)


def crown_graph() -> Graph:
    """Bộ Bẫy (F10): đồ thị Crown 8 đỉnh, Ai và Bj kề nhau khi và chỉ khi i != j.
    Thứ tự đầu vào xen kẽ A1, B1, A2, B2... (bắt buộc, nếu sắp theo mã thì bộ Bẫy mất tác dụng)."""
    order = [f"{side}{i}" for i in range(1, 5) for side in "AB"]
    subjects = [(v, v) for v in order]
    enrollments = []
    n = 0
    for i in range(1, 5):
        for j in range(1, 5):
            if i != j:
                n += 1
                enrollments += [(f"SV{n}", f"A{i}"), (f"SV{n}", f"B{j}")]
    return build_graph(subjects, enrollments)


def random_graph(seed: int, subjects: int = 30, students: int = 200) -> Graph:
    """Đồ thị ngẫu nhiên lặp lại được nhờ seed cố định, dùng cho test Zero-Conflict."""
    rng = random.Random(seed)
    ids = [f"M{i:02d}" for i in range(subjects)]
    enrollments = []
    for s in range(students):
        for subject_id in rng.sample(ids, rng.randint(2, 6)):
            enrollments.append((f"SV{s}", subject_id))
    return build_graph([(v, v) for v in ids], enrollments)


def count_conflicts(graph: Graph, color: dict[str, int]) -> int:
    """Số cạnh có hai đầu cùng ca (Zero-Conflict: phải bằng 0)."""
    return sum(1 for u, v, _ in graph.edge_list() if color[u] == color[v])
