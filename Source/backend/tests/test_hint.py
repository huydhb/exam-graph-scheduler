"""Kiểm thử thuật toán gợi ý từng bước trên lịch đang xếp (F12)."""

import unittest

from algo_fixtures import count_conflicts, crown_graph, example_graph, random_graph
from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import build_graph
from app.algorithms.hint import suggest_next_hint
from app.schemas.practice import Hint


def apply_actions(assignment: dict[str, int], actions: list[dict]) -> dict[str, int]:
    updated = dict(assignment)
    for act in actions:
        updated[act["subject_id"]] = act["to_color"]
    return updated


class HintTests(unittest.TestCase):
    def test_applying_hints_from_start_matches_dsatur_colors(self):
        for g in (example_graph(), crown_graph(), random_graph(21, subjects=18, students=120)):
            assignment: dict[str, int] = {}
            k = len(g.order)
            for _ in range(len(g.order)):
                h = Hint.model_validate(suggest_next_hint(g, assignment, k=k))
                self.assertEqual(h.type, "assign")
                assignment = apply_actions(assignment, [a.model_dump() for a in h.actions])
            done = Hint.model_validate(suggest_next_hint(g, assignment, k=k))
            self.assertEqual(done.type, "done")
            self.assertEqual(count_conflicts(g, assignment), 0)
            self.assertEqual(len(set(assignment.values())), dsatur(g, record_steps=False).colors_used)

    def test_conflict_takes_priority_and_respects_fixed_locks(self):
        g = example_graph()
        # A và B kề nhau, cùng xếp Ca 1; khóa A ở Ca 1 nên gợi ý bắt buộc chuyển B chứ không chuyển A.
        h = Hint.model_validate(suggest_next_hint(g, {"A": 0, "B": 0}, k=3, fixed={"A": 0}))
        self.assertEqual(h.type, "fix_conflict")
        self.assertEqual(len(h.actions), 1)
        self.assertEqual(h.actions[0].subject_id, "B")
        self.assertEqual(h.actions[0].from_color, 0)
        self.assertEqual(h.actions[0].to_color, 1)

    def test_single_blocker_swap_suggests_two_step_move(self):
        # Đường thẳng A - B - C - D với K = 2: nếu người dùng lỡ xếp A=0, C=1, còn B kề cả A(0) và C(1).
        # B bị kẹt cả 2 ca, nhưng C chỉ kề B (chưa tô) và D (chưa tô) nên chuyển C từ Ca 2 -> Ca 1, rồi xếp B -> Ca 2!
        g = build_graph(
            [("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")],
            [("S1", "A"), ("S1", "B"), ("S2", "B"), ("S2", "C"), ("S3", "C"), ("S3", "D")],
        )
        assignment = {"A": 0, "C": 1}
        h = Hint.model_validate(suggest_next_hint(g, assignment, k=2))
        self.assertEqual(h.type, "swap")
        self.assertEqual(len(h.actions), 2)
        after = apply_actions(assignment, [a.model_dump() for a in h.actions])
        self.assertEqual(after, {"A": 1, "C": 1, "B": 0})

        # Nếu khóa A ở Ca 1 thì không được đổi chỗ A, phải chuyển C sang Ca 1 rồi xếp B vào Ca 2.
        h_locked = Hint.model_validate(suggest_next_hint(g, assignment, k=2, fixed={"A": 0}))
        self.assertEqual(h_locked.type, "swap")
        after_locked = apply_actions(assignment, [a.model_dump() for a in h_locked.actions])
        self.assertEqual(after_locked, {"A": 0, "C": 0, "B": 1})

    def test_need_new_slot_when_triangle_has_k_2(self):
        g = example_graph()  # A, B, C là tam giác
        h = Hint.model_validate(suggest_next_hint(g, {"A": 0, "B": 1}, k=2))
        self.assertEqual(h.type, "need_new_slot")
        self.assertEqual(h.actions, [])

    def test_unassigned_fixed_subject_is_suggested_its_locked_slot(self):
        # Ví dụ Nhật nêu: C có bậc cao nhất (3), bị khóa ở Ca 3 (color_id = 2) -> phải gợi ý Ca 3 chứ không phải Ca 1.
        g = example_graph()
        h = Hint.model_validate(suggest_next_hint(g, {}, k=3, fixed={"C": 2}))
        self.assertEqual(h.type, "assign")
        self.assertEqual(h.actions[0].subject_id, "C")
        self.assertEqual(h.actions[0].to_color, 2)

        # Nếu A đang chiếm Ca 3 của C (khóa ở Ca 3), nhánh swap chỉ được dời A để nhường đúng Ca 3 cho C.
        h_swap = Hint.model_validate(suggest_next_hint(g, {"A": 2}, k=3, fixed={"C": 2}))
        self.assertEqual(h_swap.type, "swap")
        self.assertEqual(h_swap.actions[0].subject_id, "A")
        self.assertEqual(h_swap.actions[1].subject_id, "C")
        self.assertEqual(h_swap.actions[1].to_color, 2)

    def test_assignment_or_fixed_outside_k_range_raises(self):
        g = example_graph()
        with self.assertRaises(ValueError):
            suggest_next_hint(g, {"A": 5}, k=3)
        with self.assertRaises(ValueError):
            suggest_next_hint(g, {}, k=2, fixed={"C": 2})


if __name__ == "__main__":
    unittest.main()
