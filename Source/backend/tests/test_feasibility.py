"""Kiểm thử kiểm tra khả năng xếp lịch trong K ca 3 mức yes / no / unknown (F12)."""

import unittest

from algo_fixtures import count_conflicts, crown_graph, random_graph
from app.algorithms.feasibility import check_k_feasibility
from app.algorithms.graph_builder import build_graph
from app.schemas.practice import FeasibilityResult


def k4_graph():
    subjects = [(v, v) for v in ["M1", "M2", "M3", "M4"]]
    pairs = [("M1", "M2"), ("M1", "M3"), ("M1", "M4"), ("M2", "M3"), ("M2", "M4"), ("M3", "M4")]
    enrollments = [(f"S{i}", u) for i, (u, _) in enumerate(pairs)] + [
        (f"S{i}", v) for i, (_, v) in enumerate(pairs)
    ]
    return build_graph(subjects, enrollments)


class FeasibilityTests(unittest.TestCase):
    def test_crown_trap_with_k_2_is_yes(self):
        res = FeasibilityResult.model_validate(check_k_feasibility(crown_graph(), k=2))
        self.assertEqual(res.result, "yes")
        assert res.sample_assignment is not None
        self.assertEqual(count_conflicts(crown_graph(), res.sample_assignment), 0)
        self.assertTrue(all(0 <= c < 2 for c in res.sample_assignment.values()))

    def test_clique_4_with_k_3_is_no_and_returns_4_subjects(self):
        res = FeasibilityResult.model_validate(check_k_feasibility(k4_graph(), k=3))
        self.assertEqual(res.result, "no")
        self.assertEqual(len(res.clique), 4)
        self.assertIsNone(res.sample_assignment)

    def test_odd_cycle_c5_backtracking_proves_k_2_impossible(self):
        # C5 có clique lớn nhất chỉ bằng 2, nhưng quay lui vét cạn chứng minh được K = 2 vô nghiệm.
        subjects = [(v, v) for v in ["V1", "V2", "V3", "V4", "V5"]]
        edges = [("V1", "V2"), ("V2", "V3"), ("V3", "V4"), ("V4", "V5"), ("V5", "V1")]
        enrollments = [(f"S{i}", u) for i, (u, _) in enumerate(edges)] + [
            (f"S{i}", v) for i, (_, v) in enumerate(edges)
        ]
        c5 = build_graph(subjects, enrollments)
        no_res = FeasibilityResult.model_validate(check_k_feasibility(c5, k=2))
        self.assertEqual(no_res.result, "no")
        yes_res = FeasibilityResult.model_validate(check_k_feasibility(c5, k=3))
        self.assertEqual(yes_res.result, "yes")

    def test_respect_current_distinguishes_bad_partial_assignment_from_global_feasibility(self):
        # Đường thẳng A - B - C - D luôn xếp được trong 2 ca nếu làm từ đầu;
        # nhưng nếu giữ A=0 và D=0 thì B phải = 1, C phải = 1 -> trùng cạnh B-C nên không mở rộng được trong 2 ca.
        p4 = build_graph(
            [("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")],
            [("S1", "A"), ("S1", "B"), ("S2", "B"), ("S2", "C"), ("S3", "C"), ("S3", "D")],
        )
        partial = {"A": 0, "D": 0}
        global_res = FeasibilityResult.model_validate(
            check_k_feasibility(p4, k=2, assignment=partial, respect_current=False)
        )
        extend_res = FeasibilityResult.model_validate(
            check_k_feasibility(p4, k=2, assignment=partial, respect_current=True)
        )
        self.assertEqual(global_res.result, "yes")
        self.assertEqual(extend_res.result, "no")

    def test_large_graph_returns_unknown_when_heuristic_fails_and_clique_does_not_exclude_k(self):
        # C5 ghép thêm 30 đỉnh cô lập => |V| = 35 (> 30 nên không quay lui), DSATUR cần 3 ca,
        # còn clique lớn nhất chỉ bằng 2 <= K = 2 -> bắt buộc trả 'unknown', không được kết luận 'no'.
        subjects = [(f"V{i}", f"V{i}") for i in range(1, 36)]
        edges = [("V1", "V2"), ("V2", "V3"), ("V3", "V4"), ("V4", "V5"), ("V5", "V1")]
        enrollments = [(f"S{i}", u) for i, (u, _) in enumerate(edges)] + [
            (f"S{i}", v) for i, (_, v) in enumerate(edges)
        ]
        g = build_graph(subjects, enrollments)
        res = FeasibilityResult.model_validate(check_k_feasibility(g, k=2))
        self.assertEqual(res.result, "unknown")
        self.assertEqual(len(res.clique), 2)

    def test_small_graph_hitting_step_limit_returns_unknown_not_no(self):
        # C5 có 5 đỉnh (<= 30), K = 2, nhưng đặt step_limit = 2 để quay lui chạm giới hạn -> PHẢI trả 'unknown'.
        subjects = [(v, v) for v in ["V1", "V2", "V3", "V4", "V5"]]
        edges = [("V1", "V2"), ("V2", "V3"), ("V3", "V4"), ("V4", "V5"), ("V5", "V1")]
        enrollments = [(f"S{i}", u) for i, (u, _) in enumerate(edges)] + [
            (f"S{i}", v) for i, (_, v) in enumerate(edges)
        ]
        c5 = build_graph(subjects, enrollments)
        res = FeasibilityResult.model_validate(check_k_feasibility(c5, k=2, step_limit=2))
        self.assertEqual(res.result, "unknown")

    def test_precoloring_rejects_fixed_mismatch_out_of_range_and_edge_conflict(self):
        g = crown_graph()
        # 1. assignment trái với fixed khi respect_current = True
        r_mismatch = FeasibilityResult.model_validate(
            check_k_feasibility(g, k=2, assignment={"A1": 1}, fixed={"A1": 0}, respect_current=True)
        )
        self.assertEqual(r_mismatch.result, "no")
        self.assertIn("trái với khóa cố định", r_mismatch.reason)

        # 2. color_id >= K trong assignment hoặc fixed
        r_oob = FeasibilityResult.model_validate(
            check_k_feasibility(g, k=2, fixed={"A1": 2})
        )
        self.assertEqual(r_oob.result, "no")
        self.assertIn("vượt ngoài phạm vi", r_oob.reason)

        # 3. Hai môn kề nhau tiền tô cùng ca (A1 kề B2 trong đồ thị Crown)
        r_edge = FeasibilityResult.model_validate(
            check_k_feasibility(g, k=2, fixed={"A1": 0, "B2": 0})
        )
        self.assertEqual(r_edge.result, "no")
        self.assertEqual(r_edge.clique, ["A1", "B2"])


if __name__ == "__main__":
    unittest.main()
