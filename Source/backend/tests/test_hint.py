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
                self.assertGreater(len(h.candidates), 0)
                self.assertEqual(h.candidates[0].subject_id, h.actions[0].subject_id)
                assignment = apply_actions(assignment, [a.model_dump() for a in h.actions])
            done = Hint.model_validate(suggest_next_hint(g, assignment, k=k))
            self.assertEqual(done.type, "done")
            self.assertEqual(count_conflicts(g, assignment), 0)
            self.assertEqual(len(set(assignment.values())), dsatur(g, record_steps=False).colors_used)

    def test_candidates_reflect_exact_dsat_and_degree_ranking(self):
        # Sau khi tô C = 0 trên example_graph: A, B, D cùng d_sat = 1; bậc A=2, B=2, D=1.
        h = Hint.model_validate(suggest_next_hint(example_graph(), {"C": 0}, k=3))
        self.assertEqual(
            [(c.subject_id, c.dsat, c.degree) for c in h.candidates],
            [("A", 1, 2), ("B", 1, 2), ("D", 1, 1)],
        )

    def test_conflict_prioritizes_highest_shared_students_and_respects_locks(self):
        # Hai cặp xung đột: A-B (1 SV chung) và C-D (5 SV chung) -> phải ưu tiên gỡ cặp C-D trước.
        g = build_graph(
            [("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")],
            [("S0", "A"), ("S0", "B")]
            + [(f"S{i}", "C") for i in range(1, 6)]
            + [(f"S{i}", "D") for i in range(1, 6)],
        )
        h_weight = Hint.model_validate(suggest_next_hint(g, {"A": 0, "B": 0, "C": 1, "D": 1}, k=3))
        self.assertEqual(h_weight.type, "fix_conflict")
        self.assertEqual(h_weight.actions[0].subject_id, "C")

        # Khóa A ở Ca 1 nên khi A-B trùng ở Ca 1 phải chuyển B chứ không chuyển A.
        h_lock = Hint.model_validate(suggest_next_hint(example_graph(), {"A": 0, "B": 0}, k=3, fixed={"A": 0}))
        self.assertEqual(h_lock.type, "fix_conflict")
        self.assertEqual((h_lock.actions[0].subject_id, h_lock.actions[0].to_color), ("B", 1))

    def test_fix_conflict_returns_empty_actions_when_no_valid_slot_remains(self):
        # A, B, C là tam giác, cả 3 đã tô nhưng k = 2 -> không còn ca trống nào để chuyển A hay B.
        g = example_graph()
        h = Hint.model_validate(suggest_next_hint(g, {"A": 0, "B": 0, "C": 1}, k=2))
        self.assertEqual(h.type, "fix_conflict")
        self.assertEqual(h.actions, [])

    def test_single_blocker_swap_and_no_swap_when_two_blockers(self):
        g = build_graph(
            [("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")],
            [("S1", "A"), ("S1", "B"), ("S2", "B"), ("S2", "C"), ("S3", "C"), ("S3", "D")],
        )
        assignment = {"A": 0, "C": 1}
        h = Hint.model_validate(suggest_next_hint(g, assignment, k=2))
        self.assertEqual(h.type, "swap")
        self.assertEqual(apply_actions(assignment, [a.model_dump() for a in h.actions]), {"A": 1, "C": 1, "B": 0})

        # Nếu khóa A ở Ca 1 thì chuyển C sang Ca 1 rồi xếp B vào Ca 2.
        h_locked = Hint.model_validate(suggest_next_hint(g, assignment, k=2, fixed={"A": 0}))
        self.assertEqual(h_locked.type, "swap")
        self.assertEqual(apply_actions(assignment, [a.model_dump() for a in h_locked.actions]), {"A": 0, "C": 0, "B": 1})

        # Nếu Ca 1 có 2 môn kề X1, X2 cùng chặn đỉnh P (với k=1) -> KHÔNG kích hoạt swap.
        star = build_graph(
            [("P", "p"), ("X1", "x1"), ("X2", "x2")],
            [("S1", "P"), ("S1", "X1"), ("S2", "P"), ("S2", "X2")],
        )
        h_two = Hint.model_validate(suggest_next_hint(star, {"X1": 0, "X2": 0}, k=1))
        self.assertEqual(h_two.type, "need_new_slot")
        self.assertEqual(h_two.actions, [])

    def test_unassigned_fixed_subject_reserves_slot_and_avoids_deadlock(self):
        # Ví dụ 1 của Huy: example_graph(), k=3, fixed={"D": 0}, assignment={} -> xếp đủ 4 môn trong 3 ca.
        g = example_graph()
        assignment: dict[str, int] = {}
        for _ in range(len(g.order)):
            h = Hint.model_validate(suggest_next_hint(g, assignment, k=3, fixed={"D": 0}))
            self.assertEqual(h.type, "assign")
            assignment = apply_actions(assignment, [a.model_dump() for a in h.actions])
        self.assertEqual(assignment["D"], 0)
        self.assertEqual(count_conflicts(g, assignment), 0)
        self.assertEqual(len(set(assignment.values())), 3)

        # Ví dụ 2 của Huy: đường A - B - C - D, k=2, fixed={"A": 0, "D": 0}, assignment={"A": 0, "C": 1}.
        # Không bao giờ dời C -> 0 đè lên ca khóa của D.
        p4 = build_graph(
            [("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")],
            [("S1", "A"), ("S1", "B"), ("S2", "B"), ("S2", "C"), ("S3", "C"), ("S3", "D")],
        )
        h1 = Hint.model_validate(suggest_next_hint(p4, {"A": 0, "C": 1}, k=2, fixed={"A": 0, "D": 0}))
        self.assertEqual(h1.type, "assign")
        self.assertEqual((h1.actions[0].subject_id, h1.actions[0].to_color), ("D", 0))
        h2 = Hint.model_validate(suggest_next_hint(p4, {"A": 0, "C": 1, "D": 0}, k=2, fixed={"A": 0, "D": 0}))
        self.assertEqual(h2.type, "need_new_slot")

    def test_misplaced_fixed_subject_is_flagged_before_done_or_conflict(self):
        g = example_graph()
        # D đang ở Ca 2 trái với khóa Ca 1 -> KHÔNG trả done, phải gợi ý đưa D về Ca 1.
        h1 = Hint.model_validate(
            suggest_next_hint(g, {"A": 0, "B": 1, "C": 2, "D": 1}, k=3, fixed={"D": 0})
        )
        self.assertEqual(h1.type, "fix_conflict")
        self.assertEqual((h1.actions[0].subject_id, h1.actions[0].to_color), ("D", 0))

        # C đang ở Ca 3 trùng với A (Ca 3) và trái khóa Ca 1 -> đưa C về Ca 1 thay vì đẩy A vào Ca 1.
        h2 = Hint.model_validate(suggest_next_hint(g, {"A": 2, "C": 2}, k=3, fixed={"C": 0}))
        self.assertEqual(h2.type, "fix_conflict")
        self.assertEqual((h2.actions[0].subject_id, h2.actions[0].to_color), ("C", 0))

        # Hai môn kề nhau cùng bị khóa một ca trong fixed -> ValueError.
        with self.assertRaises(ValueError):
            suggest_next_hint(g, {}, k=3, fixed={"A": 0, "B": 0})

    def test_assignment_or_fixed_outside_k_range_raises(self):
        g = example_graph()
        with self.assertRaises(ValueError):
            suggest_next_hint(g, {"A": 5}, k=3)
        with self.assertRaises(ValueError):
            suggest_next_hint(g, {}, k=2, fixed={"C": 2})


if __name__ == "__main__":
    unittest.main()
