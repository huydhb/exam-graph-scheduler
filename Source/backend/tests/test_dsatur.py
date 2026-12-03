import unittest

from algo_fixtures import count_conflicts, crown_graph, example_graph, random_graph
from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import build_graph


class DsaturTests(unittest.TestCase):
    def test_example_matches_hand_run_table_in_spec(self):
        r = dsatur(example_graph())
        self.assertEqual([s["active_node"] for s in r.steps], ["C", "A", "B", "D"])
        self.assertEqual([s["assigned_color"] for s in r.steps], [0, 1, 2, 1])
        self.assertEqual([s["dsat_value"] for s in r.steps], [0, 1, 2, 1])
        self.assertEqual(r.colors_used, 3)

    def test_example_dsat_snapshots_match_spec(self):
        steps = dsatur(example_graph()).steps
        self.assertEqual(steps[0]["dsat_snapshot"], {"A": 0, "B": 0, "C": 0, "D": 0})
        self.assertEqual(steps[1]["dsat_snapshot"], {"A": 1, "B": 1, "D": 1})
        self.assertEqual(steps[2]["dsat_snapshot"], {"B": 2, "D": 1})
        self.assertEqual(steps[3]["dsat_snapshot"], {"D": 1})

    def test_example_explanations_follow_spec(self):
        steps = dsatur(example_graph()).steps
        self.assertIn("Mọi môn có d_sat = 0, chọn C vì bậc lớn nhất (3)", steps[0]["explanation"])
        self.assertIn("Ca 1 (C) và Ca 2 (A)", steps[2]["explanation"])
        self.assertIn("gán Ca 3", steps[2]["explanation"])

    def test_crown_trap_dataset_uses_2_slots(self):
        g = crown_graph()
        r = dsatur(g)
        self.assertEqual(r.colors_used, 2)
        self.assertEqual(count_conflicts(g, r.color), 0)
        self.assertIn("cùng bậc lớn nhất (3)", r.steps[0]["explanation"])
        self.assertIn("đứng trước trong dữ liệu đầu vào", r.steps[0]["explanation"])

    def test_zero_conflict_and_completeness_on_random_graphs(self):
        for seed in range(10):
            g = random_graph(seed)
            r = dsatur(g)
            self.assertEqual(count_conflicts(g, r.color), 0, f"seed {seed}")
            self.assertEqual(set(r.color), set(g.order), f"seed {seed}")

    def test_log_has_one_step_per_subject(self):
        g = random_graph(2)
        r = dsatur(g)
        self.assertEqual([s["step"] for s in r.steps], list(range(1, len(g.order) + 1)))
        self.assertEqual(sorted(s["active_node"] for s in r.steps), sorted(g.order))

    def test_dsat_value_matches_snapshot_of_active_node(self):
        for s in dsatur(random_graph(4)).steps:
            self.assertEqual(s["dsat_value"], s["dsat_snapshot"][s["active_node"]])

    def test_chosen_node_has_max_dsat_in_snapshot(self):
        for s in dsatur(random_graph(5)).steps:
            self.assertEqual(s["dsat_value"], max(s["dsat_snapshot"].values()))

    def test_tie_break_uses_original_degree_then_input_order(self):
        # P kề X và Y; X, Y rời nhau. Sau khi P tô, X và Y cùng d_sat = 1; X bậc 2, Y bậc 1.
        g = build_graph(
            [("P", "p"), ("Y", "y"), ("X", "x"), ("Q", "q")],
            [("S1", "P"), ("S1", "X"), ("S2", "P"), ("S2", "Y"), ("S3", "X"), ("S3", "Q")])
        steps = dsatur(g).steps
        self.assertEqual(steps[0]["active_node"], "P")  # bậc 2 bằng X nhưng P đứng trước
        self.assertEqual(steps[1]["active_node"], "X")  # cùng d_sat = 1, X bậc 2 > Y bậc 1

    def test_tie_break_falls_back_to_input_order(self):
        g = build_graph([("Z", "z"), ("A", "a")], [("S1", "Z"), ("S2", "A")])
        self.assertEqual([s["active_node"] for s in dsatur(g).steps], ["Z", "A"])

    def test_step_fields_follow_step_log_contract(self):
        step = dsatur(example_graph()).steps[0]
        self.assertEqual(set(step), {"step", "algorithm", "active_node", "is_fixed", "dsat_value",
                                     "dsat_snapshot", "assigned_color", "explanation"})
        self.assertEqual(step["algorithm"], "dsatur")
        self.assertFalse(step["is_fixed"])

    def test_empty_graph(self):
        r = dsatur(build_graph([], []))
        self.assertEqual(r.colors_used, 0)
        self.assertEqual(r.steps, [])

    def test_fixed_assignment_logged_first_and_updates_dsat(self):
        g = example_graph()
        r = dsatur(g, fixed={"C": 2})
        first = r.steps[0]
        self.assertTrue(first["is_fixed"])
        self.assertEqual((first["active_node"], first["assigned_color"]), ("C", 2))
        self.assertEqual(first["explanation"], "Môn bị khóa cố định vào Ca 3 theo thiết lập kỳ thi.")
        # Sau khi C khóa Ca 3, ba môn kề C có d_sat = 1 ngay ở bước kế tiếp.
        self.assertEqual(r.steps[1]["dsat_snapshot"], {"A": 1, "B": 1, "D": 1})
        self.assertEqual(count_conflicts(g, r.color), 0)
        self.assertEqual(len(r.steps), len(g.order))

    def test_fixed_slots_not_reused_by_neighbors(self):
        g = example_graph()
        r = dsatur(g, fixed={"C": 0})
        for neighbor in ("A", "B", "D"):
            self.assertNotEqual(r.color[neighbor], 0)

    def test_color_reason_excludes_higher_fixed_slots(self):
        steps = dsatur(example_graph(), fixed={"C": 2}).steps
        step_a = next(s for s in steps if s["active_node"] == "A")
        step_b = next(s for s in steps if s["active_node"] == "B")
        self.assertIn("Ca 1 chưa bị môn kề nào chiếm. Gán Ca 1.", step_a["explanation"])
        self.assertNotIn("Ca 3 đã bị chiếm", step_a["explanation"])
        self.assertIn("Kề Ca 1 (A). Ca 1 đã bị chiếm nên gán Ca 2.", step_b["explanation"])
        self.assertNotIn("Ca 3", step_b["explanation"])

    def test_conflicting_fixed_assignments_are_rejected(self):
        with self.assertRaises(ValueError):
            dsatur(example_graph(), fixed={"C": 1, "D": 1})

    def test_deterministic(self):
        g = random_graph(7)
        self.assertEqual(dsatur(g).color, dsatur(g).color)

    def test_record_steps_false_skips_log_with_same_coloring(self):
        g = random_graph(8)
        with_steps = dsatur(g, fixed={"M00": 2})
        without_steps = dsatur(g, fixed={"M00": 2}, record_steps=False)
        self.assertEqual(without_steps.color, with_steps.color)
        self.assertEqual(without_steps.colors_used, with_steps.colors_used)
        self.assertEqual(without_steps.steps, [])


if __name__ == "__main__":
    unittest.main()
