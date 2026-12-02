import unittest

from algo_fixtures import example_graph
from app.algorithms.bfs_components import connected_components
from app.algorithms.graph_builder import build_graph


class GraphBuilderTests(unittest.TestCase):
    def test_example_edges_weights_and_degrees(self):
        g = example_graph()
        self.assertEqual(g.edge_list(), [("A", "B", 1), ("A", "C", 1), ("B", "C", 1), ("C", "D", 1)])
        self.assertEqual([g.degree(v) for v in "ABCD"], [2, 2, 3, 1])
        self.assertEqual(g.max_degree(), 3)

    def test_student_counts_and_density(self):
        g = example_graph()
        self.assertEqual(g.student_count, {"A": 2, "B": 2, "C": 3, "D": 1})
        self.assertAlmostEqual(g.density(), 2 * 4 / (4 * 3))

    def test_weight_counts_shared_students(self):
        g = build_graph([("X", "x"), ("Y", "y")],
                        [("S1", "X"), ("S1", "Y"), ("S2", "X"), ("S2", "Y"), ("S3", "X")])
        self.assertEqual(g.adj["X"]["Y"], 2)
        self.assertEqual(g.adj["Y"]["X"], 2)

    def test_duplicate_enrollment_counts_once(self):
        g = build_graph([("X", "x"), ("Y", "y")], [("S1", "X"), ("S1", "X"), ("S1", "Y")])
        self.assertEqual(g.student_count["X"], 1)
        self.assertEqual(g.adj["X"]["Y"], 1)

    def test_isolated_subject_stays_a_vertex(self):
        g = build_graph([("X", "x"), ("Y", "y"), ("Z", "z")], [("S1", "X"), ("S1", "Y"), ("S2", "Z")])
        self.assertEqual(g.degree("Z"), 0)
        self.assertEqual(g.isolated(), ["Z"])

    def test_subject_without_students_stays_a_vertex(self):
        g = build_graph([("X", "x"), ("Y", "y")], [("S1", "X")])
        self.assertEqual(g.student_count["Y"], 0)
        self.assertIn("Y", g.adj)

    def test_empty_and_single_vertex_density_is_zero(self):
        self.assertEqual(build_graph([], []).density(), 0.0)
        self.assertEqual(build_graph([("X", "x")], [("S1", "X")]).density(), 0.0)

    def test_unknown_subject_is_rejected(self):
        with self.assertRaises(ValueError):
            build_graph([("X", "x")], [("S1", "ZZZ")])

    def test_duplicate_subject_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            build_graph([("X", "x"), ("X", "again")], [])


class ConnectedComponentsTests(unittest.TestCase):
    def test_example_is_one_component(self):
        self.assertEqual(connected_components(example_graph()), [["A", "B", "C", "D"]])

    def test_separate_clusters_largest_first(self):
        g = build_graph(
            [(v, v) for v in ["G", "N", "C", "L", "M", "V"]],
            [("S1", "N"), ("S1", "C"), ("S2", "C"), ("S2", "L"), ("S3", "M"), ("S3", "V")])
        parts = connected_components(g)
        self.assertEqual([len(p) for p in parts], [3, 2, 1])
        self.assertEqual(sorted(parts[0]), ["C", "L", "N"])
        self.assertEqual(sorted(parts[1]), ["M", "V"])
        self.assertEqual(parts[2], ["G"])

    def test_isolated_vertex_is_its_own_component(self):
        g = build_graph([("X", "x"), ("Y", "y")], [("S1", "X")])
        self.assertEqual(connected_components(g), [["X"], ["Y"]])

    def test_every_vertex_appears_exactly_once(self):
        g = build_graph([(f"M{i}", "m") for i in range(10)],
                        [("S1", "M0"), ("S1", "M1"), ("S2", "M5"), ("S2", "M6"), ("S3", "M6"), ("S3", "M9")])
        flat = [v for part in connected_components(g) for v in part]
        self.assertEqual(sorted(flat), sorted(g.order))

    def test_empty_graph_has_no_components(self):
        self.assertEqual(connected_components(build_graph([], [])), [])


if __name__ == "__main__":
    unittest.main()
