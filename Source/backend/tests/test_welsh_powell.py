import unittest

from algo_fixtures import count_conflicts, crown_graph, example_graph, random_graph
from app.algorithms.graph_builder import build_graph
from app.algorithms.welsh_powell import welsh_powell


class WelshPowellTests(unittest.TestCase):
    def test_example_matches_hand_run_in_spec(self):
        # Thứ tự C(3), A(2), B(2), D(1): Ca 1 = C; Ca 2 = A rồi D; Ca 3 = B.
        r = welsh_powell(example_graph())
        self.assertEqual(r.color, {"C": 0, "A": 1, "D": 1, "B": 2})
        self.assertEqual([s["active_node"] for s in r.steps], ["C", "A", "D", "B"])
        self.assertEqual(r.colors_used, 3)

    def test_crown_trap_dataset_uses_4_slots(self):
        r = welsh_powell(crown_graph())
        self.assertEqual(r.colors_used, 4)
        self.assertEqual(count_conflicts(crown_graph(), r.color), 0)

    def test_zero_conflict_and_completeness_on_random_graphs(self):
        for seed in range(10):
            g = random_graph(seed)
            r = welsh_powell(g)
            self.assertEqual(count_conflicts(g, r.color), 0, f"seed {seed}")
            self.assertEqual(set(r.color), set(g.order), f"seed {seed}")

    def test_log_has_one_step_per_subject(self):
        g = random_graph(1)
        r = welsh_powell(g)
        self.assertEqual(len(r.steps), len(g.order))
        self.assertEqual([s["step"] for s in r.steps], list(range(1, len(g.order) + 1)))
        self.assertEqual(sorted(s["active_node"] for s in r.steps), sorted(g.order))

    def test_step_fields_follow_step_log_contract(self):
        step = welsh_powell(example_graph()).steps[0]
        self.assertEqual(set(step), {"step", "algorithm", "active_node", "is_fixed", "dsat_value",
                                     "dsat_snapshot", "assigned_color", "explanation"})
        self.assertEqual(step["algorithm"], "welsh_powell")
        self.assertIsNone(step["dsat_value"])
        self.assertIsNone(step["dsat_snapshot"])
        self.assertFalse(step["is_fixed"])
        self.assertTrue(step["explanation"])

    def test_equal_degree_keeps_input_order(self):
        # Hai môn rời nhau, cùng bậc 0: giữ thứ tự đầu vào, cùng nằm Ca 1.
        g = build_graph([("Z", "z"), ("A", "a")], [("S1", "Z"), ("S2", "A")])
        r = welsh_powell(g)
        self.assertEqual([s["active_node"] for s in r.steps], ["Z", "A"])
        self.assertEqual(r.colors_used, 1)

    def test_empty_graph(self):
        r = welsh_powell(build_graph([], []))
        self.assertEqual(r.colors_used, 0)
        self.assertEqual(r.steps, [])

    def test_fixed_assignment_is_respected_and_logged_first(self):
        g = example_graph()
        r = welsh_powell(g, fixed={"D": 2})
        self.assertEqual(r.color["D"], 2)
        self.assertTrue(r.steps[0]["is_fixed"])
        self.assertEqual(r.steps[0]["active_node"], "D")
        self.assertIn("Ca 3", r.steps[0]["explanation"])
        self.assertTrue(all(not s["is_fixed"] for s in r.steps[1:]))
        self.assertEqual(count_conflicts(g, r.color), 0)
        self.assertEqual(len(r.steps), len(g.order))

    def test_fixed_neighbor_in_class_blocks_assignment(self):
        # A khóa Ca 1; B kề A nên không được xếp vào Ca 1 dù B bậc cao.
        g = example_graph()
        r = welsh_powell(g, fixed={"A": 0})
        self.assertEqual(r.color["A"], 0)
        self.assertNotEqual(r.color["B"], 0)
        self.assertEqual(count_conflicts(g, r.color), 0)

    def test_colors_used_ignores_empty_slots_between(self):
        g = build_graph([("X", "x"), ("Y", "y")], [("S1", "X"), ("S2", "Y")])
        r = welsh_powell(g, fixed={"X": 4})
        self.assertEqual(r.colors_used, len(set(r.color.values())))
        self.assertLessEqual(r.colors_used, 2)

    def test_conflicting_fixed_assignments_are_rejected(self):
        with self.assertRaises(ValueError):
            welsh_powell(example_graph(), fixed={"A": 0, "B": 0})

    def test_unknown_fixed_subject_is_rejected(self):
        with self.assertRaises(ValueError):
            welsh_powell(example_graph(), fixed={"ZZZ": 0})

    def test_deterministic(self):
        g = random_graph(3)
        self.assertEqual(welsh_powell(g).color, welsh_powell(g).color)

    def test_record_steps_false_skips_log_with_same_coloring(self):
        g = random_graph(6)
        with_steps = welsh_powell(g, fixed={"M00": 2})
        without_steps = welsh_powell(g, fixed={"M00": 2}, record_steps=False)
        self.assertEqual(without_steps.color, with_steps.color)
        self.assertEqual(without_steps.colors_used, with_steps.colors_used)
        self.assertEqual(without_steps.steps, [])


if __name__ == "__main__":
    unittest.main()
