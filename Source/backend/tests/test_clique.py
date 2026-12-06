"""Kiểm thử thuật toán tìm clique lớn nhất và cận dưới số ca (F13)."""

import unittest

from algo_fixtures import crown_graph, example_graph, random_graph
from app.algorithms.clique import analyze_lower_bound, find_max_clique
from app.algorithms.graph_builder import Graph, build_graph
from app.schemas.analysis import LowerBound


def is_valid_clique(graph: Graph, nodes: list[str]) -> bool:
    for i, u in enumerate(nodes):
        for v in nodes[i + 1:]:
            if v not in graph.adj[u]:
                return False
    return True


class CliqueTests(unittest.TestCase):
    def test_example_graph_clique_is_abc_and_both_algorithms_optimal(self):
        res = analyze_lower_bound(example_graph())
        validated = LowerBound.model_validate(res)
        self.assertEqual(validated.clique, ["A", "B", "C"])
        self.assertEqual(validated.lower_bound, 3)
        self.assertTrue(validated.is_exact)
        self.assertTrue(validated.dsatur_optimal)
        self.assertTrue(validated.welsh_powell_optimal)

    def test_crown_trap_clique_is_2_dsatur_optimal_welsh_powell_not(self):
        res = analyze_lower_bound(crown_graph())
        validated = LowerBound.model_validate(res)
        self.assertEqual(validated.lower_bound, 2)
        self.assertEqual(validated.dsatur_colors, 2)
        self.assertEqual(validated.welsh_powell_colors, 4)
        self.assertTrue(validated.dsatur_optimal)
        self.assertFalse(validated.welsh_powell_optimal)

    def test_odd_cycle_c5_omega_2_while_coloring_needs_3(self):
        # Chu trình lẻ C5: omega(C5) = 2 nhưng chi(C5) = 3 -> chưa thể chứng minh tối ưu chỉ bằng clique.
        subjects = [(v, v) for v in ["V1", "V2", "V3", "V4", "V5"]]
        edges = [("V1", "V2"), ("V2", "V3"), ("V3", "V4"), ("V4", "V5"), ("V5", "V1")]
        enrollments = [(f"S{i}", u) for i, (u, _) in enumerate(edges)] + [
            (f"S{i}", v) for i, (_, v) in enumerate(edges)
        ]
        res = analyze_lower_bound(build_graph(subjects, enrollments))
        self.assertEqual(res["lower_bound"], 2)
        self.assertFalse(res["dsatur_optimal"])

    def test_returned_clique_is_pairwise_adjacent_on_random_graphs(self):
        for seed in range(10):
            g = random_graph(seed, subjects=25, students=150)
            clique, is_exact = find_max_clique(g)
            self.assertTrue(is_exact)
            self.assertTrue(is_valid_clique(g, clique))

    def test_step_limit_marks_inexact_but_still_returns_valid_clique(self):
        g = random_graph(9, subjects=30, students=200)
        clique, is_exact = find_max_clique(g, step_limit=2)
        self.assertFalse(is_exact)
        self.assertGreaterEqual(len(clique), 1)
        self.assertTrue(is_valid_clique(g, clique))

        # Ngay cả khi step_limit = 1 trên đồ thị không rỗng, lower_bound tối thiểu bằng 1 (không báo "Đồ thị rỗng").
        tiny = analyze_lower_bound(example_graph(), step_limit=1)
        self.assertFalse(tiny["is_exact"])
        self.assertGreaterEqual(tiny["lower_bound"], 1)
        self.assertNotIn("Đồ thị rỗng", tiny["explanation"])

    def test_empty_and_edgeless_graphs(self):
        self.assertEqual(analyze_lower_bound(build_graph([], []))["lower_bound"], 0)
        edgeless = build_graph([("A", "a"), ("B", "b")], [("S1", "A"), ("S2", "B")])
        res = analyze_lower_bound(edgeless)
        self.assertEqual(res["lower_bound"], 1)
        self.assertTrue(res["dsatur_optimal"])


if __name__ == "__main__":
    unittest.main()
