"""F14 – Tô màu tham lam theo nhiều thứ tự đỉnh ngẫu nhiên.

Chứng minh thứ tự chọn đỉnh quyết định số ca cần dùng khi tô tham lam tuần tự,
từ đó giải thích vai trò chiến lược chọn đỉnh của Welsh–Powell và DSATUR.
Python thuần (random.Random với seed cố định), không dùng thư viện đồ thị.
"""

from __future__ import annotations

import random

from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import Graph
from app.algorithms.welsh_powell import welsh_powell


def greedy_color_in_order(graph: Graph, vertex_order: list[str]) -> dict[str, int]:
    """Tô màu tham lam tuần tự theo đúng thứ tự đỉnh truyền vào."""
    color: dict[str, int] = {}
    for v in vertex_order:
        neighbor_colors = {color[u] for u in graph.adj[v] if u in color}
        c = 0
        while c in neighbor_colors:
            c += 1
        color[v] = c
    return color


def evaluate_random_orders(graph: Graph, n: int = 100, seed: int = 42) -> dict:
    """Thử n thứ tự đỉnh ngẫu nhiên (1 <= n <= 1000) trên đồ thị xung đột thuần (F14)."""
    if n < 1 or n > 1000:
        raise ValueError("Số lần thử n phải nằm trong đoạn [1, 1000].")

    wp_colors = welsh_powell(graph, record_steps=False).colors_used
    ds_colors = dsatur(graph, record_steps=False).colors_used

    if not graph.order:
        return {
            "n": n,
            "seed": seed,
            "histogram": {"0": n},
            "best": 0,
            "worst": 0,
            "mean": 0.0,
            "welsh_powell_colors": 0,
            "dsatur_colors": 0,
        }

    rng = random.Random(seed)
    counts: dict[int, int] = {}
    total_colors = 0
    for _ in range(n):
        perm = list(graph.order)
        rng.shuffle(perm)
        coloring = greedy_color_in_order(graph, perm)
        k = max(coloring.values()) + 1
        counts[k] = counts.get(k, 0) + 1
        total_colors += k

    histogram = {str(k): counts[k] for k in sorted(counts)}
    return {
        "n": n,
        "seed": seed,
        "histogram": histogram,
        "best": min(counts),
        "worst": max(counts),
        "mean": round(total_colors / n, 2),
        "welsh_powell_colors": wp_colors,
        "dsatur_colors": ds_colors,
    }
