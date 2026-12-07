"""Kiểm thử tích hợp cho 3 endpoint phân tích & so sánh thuật toán (F13 /lower-bound, F14 /random-orders, F08 /benchmark)."""

import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


class AnalysisApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._prev_env = os.environ.get("EXAMGRAPH_DB_PATH")
        os.environ["EXAMGRAPH_DB_PATH"] = str(Path(self._tmp.name) / "test_analysis.db")
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        if self._prev_env is None:
            os.environ.pop("EXAMGRAPH_DB_PATH", None)
        else:
            os.environ["EXAMGRAPH_DB_PATH"] = self._prev_env
        self._tmp.cleanup()

    def test_lower_bound_on_crown_and_small_and_missing_dataset(self) -> None:
        res = self.client.get("/api/lower-bound?dataset_id=counterexample")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["lower_bound"], 2)
        self.assertEqual(len(body["clique"]), 2)
        self.assertTrue(body["is_exact"])
        self.assertEqual(body["welsh_powell_colors"], 4)
        self.assertEqual(body["dsatur_colors"], 2)
        self.assertFalse(body["welsh_powell_optimal"])
        self.assertTrue(body["dsatur_optimal"])
        self.assertIn("2", body["explanation"])

        # Mặc định không truyền dataset_id sẽ lấy bộ hiện hành (small).
        small = self.client.get("/api/lower-bound")
        self.assertEqual(small.status_code, 200)
        s_body = small.json()
        self.assertGreaterEqual(s_body["lower_bound"], 1)
        self.assertLessEqual(s_body["lower_bound"], s_body["dsatur_colors"])
        self.assertLessEqual(s_body["lower_bound"], s_body["welsh_powell_colors"])

        missing = self.client.get("/api/lower-bound?dataset_id=khong-ton-tai")
        self.assertEqual(missing.status_code, 404)

    def test_random_orders_deterministic_and_query_bounds(self) -> None:
        r1 = self.client.get("/api/random-orders?dataset_id=counterexample&n=50&seed=42")
        r2 = self.client.get("/api/random-orders?dataset_id=counterexample&n=50&seed=42")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r1.json(), r2.json())

        body = r1.json()
        self.assertEqual(body["n"], 50)
        self.assertEqual(body["seed"], 42)
        self.assertEqual(sum(body["histogram"].values()), 50)
        self.assertTrue(all(isinstance(k, str) for k in body["histogram"]))
        self.assertEqual(body["welsh_powell_colors"], 4)
        self.assertEqual(body["dsatur_colors"], 2)
        self.assertLessEqual(body["best"], body["mean"])
        self.assertLessEqual(body["mean"], body["worst"])

        # n vượt ngoài [1, 1000] → FastAPI validation 422; dataset không tồn tại → 404
        self.assertEqual(self.client.get("/api/random-orders?n=0").status_code, 422)
        self.assertEqual(self.client.get("/api/random-orders?n=1001").status_code, 422)
        self.assertEqual(
            self.client.get("/api/random-orders?dataset_id=khong-ton-tai").status_code, 404
        )

    def test_benchmark_compares_welsh_powell_and_dsatur_and_respects_config(self) -> None:
        self.assertEqual(
            self.client.post("/api/datasets/counterexample/activate").status_code, 200
        )

        res = self.client.get("/api/benchmark")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["dataset"]["id"], "counterexample")
        self.assertEqual(body["dataset"]["vertices"], 8)
        self.assertGreater(body["dataset"]["students"], 0)
        self.assertEqual(body["dataset"]["edges"], 12)
        self.assertEqual(body["lower_bound"], 2)

        by_algo = {item["algorithm"]: item for item in body["results"]}
        self.assertEqual(set(by_algo.keys()), {"welsh_powell", "dsatur"})

        wp = by_algo["welsh_powell"]
        ds = by_algo["dsatur"]
        self.assertEqual(wp["colors_used"], 4)
        self.assertEqual(ds["colors_used"], 2)
        self.assertGreaterEqual(wp["execution_time_ms"], 0.0)
        self.assertGreaterEqual(ds["execution_time_ms"], 0.0)
        self.assertGreater(wp["peak_rooms"], 0)
        self.assertGreater(ds["peak_rooms"], 0)
        self.assertGreaterEqual(wp["total_allocations"], 8)
        self.assertGreaterEqual(ds["total_allocations"], 8)
        self.assertTrue(wp["is_valid"])
        self.assertTrue(ds["is_valid"])

        # Giảm max_slots = 3 trong cấu hình F11 → Welsh–Powell (4 ca) thành is_valid=False, DSATUR (2 ca) vẫn True.
        cfg = self.client.get("/api/config?dataset_id=counterexample").json()
        cfg["max_slots"] = 3
        self.assertEqual(
            self.client.put("/api/config?dataset_id=counterexample", json=cfg).status_code, 200
        )

        res_tight = self.client.get("/api/benchmark?dataset_id=counterexample")
        self.assertEqual(res_tight.status_code, 200)
        tight_by_algo = {item["algorithm"]: item for item in res_tight.json()["results"]}
        self.assertFalse(tight_by_algo["welsh_powell"]["is_valid"])
        self.assertTrue(tight_by_algo["dsatur"]["is_valid"])

        # Khóa cố định A1=0 và B2=0 (mâu thuẫn trực tiếp) ở DB hoặc dataset không tồn tại → 404 cho dataset thiếu.
        self.assertEqual(self.client.get("/api/benchmark?dataset_id=khong-ton-tai").status_code, 404)


if __name__ == "__main__":
    unittest.main()
