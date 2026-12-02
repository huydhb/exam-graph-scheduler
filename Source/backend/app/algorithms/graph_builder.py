"""F02 – Dựng đồ thị xung đột G = (V, E, w).

Đỉnh = môn thi; cạnh (u, v) = hai môn có ít nhất 1 sinh viên học chung;
trọng số w(u, v) = số sinh viên học chung hai môn.
Python thuần (dict, set, list), không dùng thư viện đồ thị, không đọc file hay CSDL.
"""

from dataclasses import dataclass, field


@dataclass
class Graph:
    order: list[str]  # mã môn theo thứ tự xuất hiện trong dữ liệu đầu vào (dùng để phá hòa)
    names: dict[str, str]
    student_count: dict[str, int]  # sĩ số từng môn
    adj: dict[str, dict[str, int]]  # danh sách kề có trọng số: adj[u][v] = w(u, v)
    index: dict[str, int] = field(init=False)  # vị trí của môn trong order

    def __post_init__(self) -> None:
        self.index = {v: i for i, v in enumerate(self.order)}

    def degree(self, v: str) -> int:
        """deg(v) = số môn trùng sinh viên với môn v (số đỉnh kề)."""
        return len(self.adj[v])

    def neighbors(self, v: str) -> list[str]:
        """Các đỉnh kề của v, sắp theo thứ tự đầu vào để kết quả luôn lặp lại được."""
        return sorted(self.adj[v], key=self.index.__getitem__)

    def edge_list(self) -> list[tuple[str, str, int]]:
        """Mỗi cạnh đúng một lần dưới dạng (u, v, w), u đứng trước v trong dữ liệu đầu vào."""
        edges = []
        for u in self.order:
            for v in self.neighbors(u):
                if self.index[v] > self.index[u]:
                    edges.append((u, v, self.adj[u][v]))
        return edges

    def density(self) -> float:
        """Mật độ = 2|E| / (|V|(|V|-1)); bằng 0.0 nếu có ít hơn 2 đỉnh."""
        n = len(self.order)
        if n < 2:
            return 0.0
        return 2 * len(self.edge_list()) / (n * (n - 1))

    def max_degree(self) -> int:
        return max((self.degree(v) for v in self.order), default=0)

    def isolated(self) -> list[str]:
        """Các đỉnh cô lập (bậc 0): môn không trùng sinh viên với môn nào."""
        return [v for v in self.order if self.degree(v) == 0]


def build_graph(subjects: list[tuple[str, str]], enrollments: list[tuple[str, str]]) -> Graph:
    """Dựng đồ thị từ danh sách môn và danh sách đăng ký.

    subjects: [(subject_id, subject_name), ...] theo thứ tự đầu vào.
    enrollments: [(mssv, subject_id), ...]; đăng ký trùng tự bị loại nhờ dùng set.
    Độ phức tạp O(tổng bình phương số môn của mỗi sinh viên), thường rất nhỏ (4-8 môn/SV).
    """
    order = [subject_id for subject_id, _ in subjects]
    if len(set(order)) != len(order):
        raise ValueError("Mã môn bị trùng trong danh sách môn.")
    known = set(order)

    # Bước 1: gom môn theo từng sinh viên (set loại đăng ký trùng).
    subjects_of: dict[str, set[str]] = {}
    for mssv, subject_id in enrollments:
        if subject_id not in known:
            raise ValueError(f"Đăng ký môn không có trong danh sách môn: {subject_id}")
        subjects_of.setdefault(mssv, set()).add(subject_id)

    # Bước 2: sĩ số; bước 3: khởi tạo đủ đỉnh để giữ cả đỉnh cô lập.
    student_count = {v: 0 for v in order}
    adj: dict[str, dict[str, int]] = {v: {} for v in order}

    # Bước 4: mỗi sinh viên cộng 1 vào trọng số của mọi cặp môn mà sinh viên đó học.
    for taken in subjects_of.values():
        listed = sorted(taken)
        for subject_id in listed:
            student_count[subject_id] += 1
        for i, u in enumerate(listed):
            for v in listed[i + 1:]:
                adj[u][v] = adj[u].get(v, 0) + 1
                adj[v][u] = adj[v].get(u, 0) + 1

    return Graph(order=order, names=dict(subjects), student_count=student_count, adj=adj)
