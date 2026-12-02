"""F03 – Thành phần liên thông bằng BFS.

Mỗi thành phần là một cụm môn không có sinh viên chung với cụm khác,
nên các cụm có thể xếp lịch riêng. Tách cụm để phân tích và hiển thị,
KHÔNG làm giảm số ca cần dùng.
"""

from collections import deque

from app.algorithms.graph_builder import Graph


def connected_components(graph: Graph) -> list[list[str]]:
    """Trả về các cụm (danh sách mã môn), cụm lớn trước.

    Duyệt hàng đợi (BFS) từ mỗi đỉnh chưa thăm theo thứ tự đầu vào.
    Độ phức tạp O(|V| + |E|).
    """
    visited: set[str] = set()
    components: list[list[str]] = []
    for start in graph.order:
        if start in visited:
            continue
        visited.add(start)
        queue = deque([start])
        component = []
        while queue:
            u = queue.popleft()
            component.append(u)
            for v in graph.neighbors(u):
                if v not in visited:
                    visited.add(v)
                    queue.append(v)
        components.append(component)
    # sorted ổn định: cụm bằng kích thước giữ thứ tự phát hiện (theo thứ tự đầu vào)
    return sorted(components, key=len, reverse=True)
