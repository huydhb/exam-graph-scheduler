"""Kiểm thử tô màu tham lam theo nhiều thứ tự đỉnh ngẫu nhiên (F14)."""

import random
import unittest

from algo_fixtures import count_conflicts, crown_graph, random_graph
from app.algorithms.graph_builder import build_graph
from app.algorithms.random_orders import evaluate_random_orders, greedy_color_in_order
from app.schemas.analysis import RandomOrders


class RandomOrdersTests(unittest.TestCase):
    def test_same_seed_gives_identical_distribution(self):
        g = random_graph(11)
        first = evaluate_random_orders(g, n=80, seed=42)
        second = evaluate_random_orders(g, n=80, seed=42)
        self.assertEqual(first, second)
        validated = RandomOrders.model_validate(first)
        self.assertEqual(sum(validated.histogram.values()), 80)
        self.assertLessEqual(validated.best, validated.mean)
        self.assertLessEqual(validated.mean, validated.worst)

    def test_crown_trap_shows_spread_between_2_and_4_slots(self):
        res = evaluate_random_orders(crown_graph(), n=100, seed=42)
        self.assertEqual(res["dsatur_colors"], 2)
        self.assertEqual(res["welsh_powell_colors"], 4)
        self.assertEqual(res["best"], 2)
        self.assertGreaterEqual(res["worst"], 3)

    def test_every_greedy_permutation_produces_zero_conflicts(self):
        g = random_graph(15)
        rng = random.Random(99)
        for _ in range(25):
            perm = list(g.order)
            rng.shuffle(perm)
            coloring = greedy_color_in_order(g, perm)
            self.assertEqual(count_conflicts(g, coloring), 0)
            self.assertEqual(set(coloring), set(g.order))

    def test_bounds_on_n_and_empty_graph(self):
        g = build_graph([], [])
        empty_res = evaluate_random_orders(g, n=10, seed=1)
        self.assertEqual(empty_res["histogram"], {"0": 10})
        with self.assertRaises(ValueError):
            evaluate_random_orders(g, n=0)
        with self.assertRaises(ValueError):
            evaluate_random_orders(g, n=1001)


if __name__ == "__main__":
    unittest.main()
