"""Kiểm thử tích hợp cho T8: SQLite repositories + REST API lõi (/datasets, /config, /graph, /runs, /schedule)."""

import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


class CoreApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._prev_env = os.environ.get("EXAMGRAPH_DB_PATH")
        os.environ["EXAMGRAPH_DB_PATH"] = str(Path(self._tmp.name) / "test_examgraph.db")
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        if self._prev_env is None:
            os.environ.pop("EXAMGRAPH_DB_PATH", None)
        else:
            os.environ["EXAMGRAPH_DB_PATH"] = self._prev_env
        self._tmp.cleanup()

    def test_samples_and_activate_flow(self) -> None:
        res = self.client.get("/api/datasets/samples")
        self.assertEqual(res.status_code, 200)
        samples = res.json()
        ids = [item["dataset_id"] for item in samples]
        self.assertEqual(ids, ["small", "medium", "large", "counterexample"])
        self.assertEqual(
            [item["dataset_id"] for item in samples if item["is_active"]],
            ["small"],
        )

        act = self.client.post("/api/datasets/counterexample/activate")
        self.assertEqual(act.status_code, 200)
        self.assertEqual(act.json(), {"active_dataset_id": "counterexample"})

        samples_after = self.client.get("/api/datasets/samples").json()
        self.assertEqual(
            [item["dataset_id"] for item in samples_after if item["is_active"]],
            ["counterexample"],
        )

        missing = self.client.post("/api/datasets/khong-ton-tai/activate")
        self.assertEqual(missing.status_code, 404)

    def test_crown_trap_welsh_powell_4_vs_dsatur_2_via_api(self) -> None:
        wp = self.client.post(
            "/api/runs", json={"algorithm": "welsh_powell", "dataset_id": "counterexample"}
        )
        self.assertEqual(wp.status_code, 200)
        wp_data = wp.json()
        self.assertEqual(wp_data["metrics"]["colors_used"], 4)
        self.assertTrue(wp_data["metrics"]["is_valid"])
        self.assertEqual(len(wp_data["steps"]), 8)

        ds = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        )
        self.assertEqual(ds.status_code, 200)
        ds_data = ds.json()
        self.assertEqual(ds_data["metrics"]["colors_used"], 2)
        self.assertTrue(ds_data["metrics"]["is_valid"])
        self.assertEqual(len(ds_data["steps"]), 8)

        graph_res = self.client.get("/api/graph?dataset_id=counterexample")
        self.assertEqual(graph_res.status_code, 200)
        g = graph_res.json()
        self.assertEqual(g["algorithm"], "dsatur")
        self.assertTrue(all(n["color_id"] in (0, 1) for n in g["nodes"]))
        self.assertTrue(all(len(n["room_ids"]) >= 1 for n in g["nodes"]))

    def test_config_validation_and_fixed_assignment_applied_to_run(self) -> None:
        cfg_res = self.client.get("/api/config?dataset_id=small")
        self.assertEqual(cfg_res.status_code, 200)
        cfg = cfg_res.json()

        # Ca chồng giờ -> HTTP 400
        bad_slots = {**cfg, "slot_times": [
            {"start": "07:30", "end": "09:30"},
            {"start": "09:00", "end": "11:00"},
            {"start": "13:30", "end": "15:30"},
        ]}
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=bad_slots).status_code, 400)

        # Hai môn có chung sinh viên khóa cùng ca -> HTTP 400
        graph = self.client.get("/api/graph?dataset_id=small").json()
        first_edge = graph["edges"][0]
        bad_locks = {**cfg, "fixed_assignments": [
            {"subject_id": first_edge["source"], "color_id": 0},
            {"subject_id": first_edge["target"], "color_id": 0},
        ]}
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=bad_locks).status_code, 400)

        # Khóa hợp lệ 1 môn vào Ca 3 (color_id = 2) -> thuật toán phải tôn trọng và ghi bước đầu is_fixed = True
        first_subject = graph["nodes"][0]["id"]
        good_cfg = {**cfg, "fixed_assignments": [{"subject_id": first_subject, "color_id": 2}]}
        put_ok = self.client.put("/api/config?dataset_id=small", json=good_cfg)
        self.assertEqual(put_ok.status_code, 200)

        run = self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"}).json()
        self.assertTrue(run["steps"][0]["is_fixed"])
        self.assertEqual(run["steps"][0]["active_node"], first_subject)
        self.assertEqual(run["steps"][0]["assigned_color"], 2)
        locked_node = next(n for n in run["nodes"] if n["id"] == first_subject)
        self.assertEqual(locked_node["color_id"], 2)

    def test_schedule_updates_with_config_and_reallocate_rooms_warns_on_shortage(self) -> None:
        # Chưa chạy thuật toán -> danh sách ca rỗng
        empty_sched = self.client.get("/api/schedule?dataset_id=small").json()
        self.assertEqual(empty_sched["slots"], [])

        # Chạy DSATUR -> có lịch thi
        self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"})
        sched = self.client.get("/api/schedule?dataset_id=small").json()
        self.assertGreater(len(sched["slots"]), 0)
        self.assertEqual(sched["slots"][0]["start"], "07:30")

        # Đổi giờ Ca 1 sang 07:00–09:00 (không chồng Ca 2 lúc 09:45) và tắt gần hết phòng
        cfg = self.client.get("/api/config?dataset_id=small").json()
        cfg["slot_times"][0] = {"start": "07:00", "end": "09:00"}
        for idx, room in enumerate(cfg["rooms"]):
            room["active"] = idx == 0  # chỉ bật 1 phòng duy nhất
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)

        realloc = self.client.post("/api/schedule/allocate-rooms?dataset_id=small")
        self.assertEqual(realloc.status_code, 200)
        updated = realloc.json()
        self.assertEqual(updated["slots"][0]["start"], "07:00")
        self.assertGreater(len(updated["warnings"]), 0)

    def test_concurrent_requests_work_across_fastapi_threadpool_with_wal(self) -> None:
        endpoints = [
            "/api/datasets/samples",
            "/api/graph?dataset_id=small",
            "/api/config?dataset_id=small",
            "/api/schedule?dataset_id=small",
        ] * 3

        def fetch(url: str) -> int:
            with TestClient(app) as local_client:
                return local_client.get(url).status_code

        with ThreadPoolExecutor(max_workers=6) as pool:
            statuses = list(pool.map(fetch, endpoints))
        self.assertEqual(statuses, [200] * len(endpoints))

        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(mode.lower(), "wal")

    def test_write_endpoints_commit_before_returning_http_200(self) -> None:
        run_res = self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"})
        self.assertEqual(run_res.status_code, 200)
        run_id = run_res.json()["run_id"]

        # Mở kết nối độc lập ngay sau HTTP 200 phải thấy ngay dữ liệu đã commit.
        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            found = conn.execute(
                "SELECT run_id FROM algorithm_runs WHERE run_id = ?", (run_id,)
            ).fetchone()
        finally:
            conn.close()
        self.assertIsNotNone(found)

        sched_res = self.client.get(f"/api/schedule?run_id={run_id}")
        self.assertEqual(sched_res.status_code, 200)
        self.assertGreater(len(sched_res.json()["slots"]), 0)

    def test_deleting_or_shrinking_rooms_preserves_all_subjects_and_updates_schedule(self) -> None:
        run = self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"}).json()
        first_run_id = run["run_id"]
        # Tạo thêm 1 lần chạy cũ khác để kiểm chứng lần chạy lịch sử không bị mất môn khi xóa phòng.
        self.client.post("/api/runs", json={"algorithm": "welsh_powell", "dataset_id": "small"})

        # Xóa 1 phòng khỏi cấu hình -> cả lần chạy hiện hành lẫn lần chạy trước đó đều phải giữ đủ 10 môn.
        cfg = self.client.get("/api/config?dataset_id=small").json()
        removed_room = cfg["rooms"][-1]["room_id"]
        cfg["rooms"] = [r for r in cfg["rooms"] if r["room_id"] != removed_room]
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)

        for url in ("/api/schedule?dataset_id=small", f"/api/schedule?run_id={first_run_id}"):
            sched = self.client.get(url).json()
            subjects_in_sched = {
                a["subject_id"] for slot in sched["slots"] for a in slot["allocations"]
            }
            self.assertEqual(len(subjects_in_sched), 10)

        # Giảm sức chứa mọi phòng còn lại xuống 1 chỗ -> GET /api/schedule phải lập tức tuân thủ sức chứa và báo thiếu chỗ.
        for r in cfg["rooms"]:
            r["capacity"] = 1
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)

        shrunk = self.client.get("/api/schedule?dataset_id=small").json()
        for slot in shrunk["slots"]:
            for alloc in slot["allocations"]:
                if alloc["room_id"] is not None:
                    self.assertLessEqual(alloc["student_count"], 1)
        self.assertTrue(any(w["shortage"] and w["shortage"] > 0 for w in shrunk["warnings"]))

    def test_exceeding_max_slots_marks_run_invalid_and_adds_schedule_warning(self) -> None:
        cfg = self.client.get("/api/config?dataset_id=small").json()
        cfg["max_slots"] = 1
        cfg["fixed_assignments"] = []
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)

        for algo in ("dsatur", "welsh_powell"):
            run = self.client.post("/api/runs", json={"algorithm": algo, "dataset_id": "small"}).json()
            self.assertGreater(run["metrics"]["colors_used"], 1)
            self.assertFalse(run["metrics"]["is_valid"])

        sched = self.client.get("/api/schedule?dataset_id=small").json()
        self.assertTrue(any("K = 1" in w["message"] for w in sched["warnings"]))


if __name__ == "__main__":
    unittest.main()
