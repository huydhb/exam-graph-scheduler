"""Kiểm thử tích hợp cho 5 endpoint tự xếp lịch F12 (/validate, /hint, /feasibility, /practice/*)."""

import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


class PracticeApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._db_path = Path(self._tmp.name) / "test_practice.db"
        self._prev_env = os.environ.get("EXAMGRAPH_DB_PATH")
        os.environ["EXAMGRAPH_DB_PATH"] = str(self._db_path)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        if self._prev_env is None:
            os.environ.pop("EXAMGRAPH_DB_PATH", None)
        else:
            os.environ["EXAMGRAPH_DB_PATH"] = self._prev_env
        self._tmp.cleanup()

    def _activate_counterexample(self) -> None:
        res = self.client.post("/api/datasets/counterexample/activate")
        self.assertEqual(res.status_code, 200)

    def test_validate_conflicts_unassigned_heavy_and_bad_input(self) -> None:
        self._activate_counterexample()

        empty = self.client.post("/api/validate", json={"assignment": {}, "k": 4})
        self.assertEqual(empty.status_code, 200)
        body = empty.json()
        self.assertEqual(body["conflicts"], [])
        self.assertEqual(len(body["unassigned"]), 8)
        self.assertEqual(body["heavy_students"], 0)

        # Trên bộ Crown: A1 nối với B2, B3, B4 → xếp A1 và B2 cùng Ca 1 phải báo xung đột.
        conflict = self.client.post("/api/validate", json={"assignment": {"a1": 0, "B2": 0}, "k": 4})
        self.assertEqual(conflict.status_code, 200)
        c_body = conflict.json()
        self.assertEqual(len(c_body["conflicts"]), 1)
        self.assertEqual({c_body["conflicts"][0]["a"], c_body["conflicts"][0]["b"]}, {"A1", "B2"})
        self.assertGreater(c_body["conflicts"][0]["student_count"], 0)
        self.assertEqual(len(c_body["unassigned"]), 6)

        # Đặt toàn bộ môn vào Ca 1 và Ca 2 cùng một ngày (max_exams_per_day = 2) → có SV thi >= 2 môn/ngày.
        full_two = {
            "A1": 0, "A2": 0, "A3": 0, "A4": 0,
            "B1": 1, "B2": 1, "B3": 1, "B4": 1,
        }
        valid = self.client.post("/api/validate", json={"assignment": full_two, "k": 4})
        self.assertEqual(valid.status_code, 200)
        v_body = valid.json()
        self.assertEqual(v_body["conflicts"], [])
        self.assertEqual(v_body["unassigned"], [])
        self.assertGreater(v_body["heavy_students"], 0)

        # Môn không tồn tại → 400
        unknown = self.client.post("/api/validate", json={"assignment": {"MON_AO": 0}})
        self.assertEqual(unknown.status_code, 400)

        # Trùng mã môn khác chữ hoa/thường với 2 ca khác nhau → 400
        dup = self.client.post("/api/validate", json={"assignment": {"a1": 0, "A1": 1}})
        self.assertEqual(dup.status_code, 400)

        # color_id quá lớn vượt biên ngày → 400 (không rò rỉ 500)
        huge = self.client.post("/api/validate", json={"assignment": {"A1": 50000}})
        self.assertEqual(huge.status_code, 400)

    def test_hint_loop_completes_crown_in_two_slots_and_respects_fixed(self) -> None:
        self._activate_counterexample()

        assignment: dict[str, int] = {}
        for _ in range(12):
            res = self.client.post("/api/hint", json={"assignment": assignment, "k": 2})
            self.assertEqual(res.status_code, 200)
            hint = res.json()
            if hint["type"] == "done":
                break
            self.assertIn(hint["type"], {"assign", "swap"})
            for act in hint["actions"]:
                assignment[act["subject_id"]] = act["to_color"]
        else:
            self.fail("Vòng lặp gợi ý không kết thúc sau 12 bước trên đồ thị 8 môn.")

        self.assertEqual(len(assignment), 8)
        self.assertEqual(len(set(assignment.values())), 2)

        # Khi có xung đột → ưu tiên fix_conflict.
        fix = self.client.post("/api/hint", json={"assignment": {"A1": 0, "B2": 0}, "k": 2})
        self.assertEqual(fix.status_code, 200)
        self.assertEqual(fix.json()["type"], "fix_conflict")

        # Khóa cố định A1 ở Ca 2 (color_id = 1) qua cấu hình F11 → /api/hint phải đọc từ SQLite.
        cfg = self.client.get("/api/config?dataset_id=counterexample").json()
        cfg["fixed_assignments"] = [{"subject_id": "A1", "color_id": 1}]
        put_res = self.client.put("/api/config?dataset_id=counterexample", json=cfg)
        self.assertEqual(put_res.status_code, 200)

        first = self.client.post("/api/hint", json={"assignment": {}, "k": 2})
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["type"], "assign")
        self.assertEqual(first.json()["actions"], [{"subject_id": "A1", "from_color": None, "to_color": 1}])

        misplaced = self.client.post("/api/hint", json={"assignment": {"A1": 0}, "k": 2})
        self.assertEqual(misplaced.status_code, 200)
        self.assertEqual(misplaced.json()["type"], "fix_conflict")
        self.assertEqual(
            misplaced.json()["actions"], [{"subject_id": "A1", "from_color": 0, "to_color": 1}]
        )

        # color_id >= k → 400
        out_of_range = self.client.post("/api/hint", json={"assignment": {"A1": 3}, "k": 2})
        self.assertEqual(out_of_range.status_code, 400)

    def test_feasibility_yes_no_and_respect_current(self) -> None:
        self._activate_counterexample()

        ok = self.client.post(
            "/api/feasibility", json={"assignment": {}, "k": 2, "respect_current": False}
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["result"], "yes")
        self.assertEqual(len(ok.json()["sample_assignment"]), 8)

        impossible = self.client.post(
            "/api/feasibility", json={"assignment": {}, "k": 1, "respect_current": False}
        )
        self.assertEqual(impossible.status_code, 200)
        self.assertEqual(impossible.json()["result"], "no")
        self.assertEqual(len(impossible.json()["clique"]), 2)

        # Đặt A1=0 và A2=1 làm đồ thị Crown không thể tô trong 2 ca nếu giữ nguyên lịch đang xếp.
        bad_current = self.client.post(
            "/api/feasibility",
            json={"assignment": {"A1": 0, "A2": 1}, "k": 2, "respect_current": True},
        )
        self.assertEqual(bad_current.status_code, 200)
        self.assertEqual(bad_current.json()["result"], "no")

        # Nhưng bỏ respect_current thì vẫn xếp được từ đầu trong 2 ca.
        ignore_current = self.client.post(
            "/api/feasibility",
            json={"assignment": {"A1": 0, "A2": 1}, "k": 2, "respect_current": False},
        )
        self.assertEqual(ignore_current.status_code, 200)
        self.assertEqual(ignore_current.json()["result"], "yes")

        # Môn không tồn tại → 400
        bad_subj = self.client.post("/api/feasibility", json={"assignment": {"UNKNOWN": 0}, "k": 2})
        self.assertEqual(bad_subj.status_code, 400)

    def test_auto_complete_respects_partial_and_fixed_and_rejects_conflicts(self) -> None:
        self._activate_counterexample()
        cfg = self.client.get("/api/config?dataset_id=counterexample").json()
        cfg["fixed_assignments"] = [{"subject_id": "A1", "color_id": 1}]
        self.assertEqual(
            self.client.put("/api/config?dataset_id=counterexample", json=cfg).status_code, 200
        )

        res = self.client.post("/api/practice/auto-complete", json={"assignment": {"B1": 0}})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(len(data["assignment"]), 8)
        self.assertEqual(data["assignment"]["A1"], 1)
        self.assertEqual(data["assignment"]["B1"], 0)
        self.assertEqual(data["colors_used"], 2)

        # Lịch đang xếp có xung đột → 400
        conflict = self.client.post(
            "/api/practice/auto-complete", json={"assignment": {"A2": 0, "B3": 0}}
        )
        self.assertEqual(conflict.status_code, 400)

        # Lịch đang xếp trái ca khóa F11 → 400
        wrong_fixed = self.client.post(
            "/api/practice/auto-complete", json={"assignment": {"A1": 0}}
        )
        self.assertEqual(wrong_fixed.status_code, 400)

        # Lịch đang xếp đụng ca khóa của môn kề (B2 kề A1, mà A1 khóa ở Ca 2) → 400
        hit_locked_neighbor = self.client.post(
            "/api/practice/auto-complete", json={"assignment": {"B2": 1}}
        )
        self.assertEqual(hit_locked_neighbor.status_code, 400)

        # color_id vượt biên ngày → 400 (nhất quán với /api/validate và /api/practice/save)
        huge_slot = self.client.post(
            "/api/practice/auto-complete", json={"assignment": {"B1": 50000}}
        )
        self.assertEqual(huge_slot.status_code, 400)

    def test_save_practice_schedule_validation_persistence_and_active_state(self) -> None:
        self._activate_counterexample()
        cfg = self.client.get("/api/config?dataset_id=counterexample").json()
        cfg["fixed_assignments"] = [{"subject_id": "A1", "color_id": 0}]
        self.assertEqual(
            self.client.put("/api/config?dataset_id=counterexample", json=cfg).status_code, 200
        )

        # Chưa xếp đủ môn → 400
        incomplete = self.client.post("/api/practice/save", json={"assignment": {"A1": 0}})
        self.assertEqual(incomplete.status_code, 400)

        # Đủ 8 môn nhưng có xung đột → 400
        conflicting = {
            "A1": 0, "A2": 0, "A3": 0, "A4": 0,
            "B1": 1, "B2": 0, "B3": 1, "B4": 1,
        }
        self.assertEqual(
            self.client.post("/api/practice/save", json={"assignment": conflicting}).status_code, 400
        )

        # Đủ 8 môn, không xung đột nhưng vi phạm khóa A1=0 → 400
        violate_fixed = {
            "A1": 1, "A2": 1, "A3": 1, "A4": 1,
            "B1": 0, "B2": 0, "B3": 0, "B4": 0,
        }
        self.assertEqual(
            self.client.post("/api/practice/save", json={"assignment": violate_fixed}).status_code,
            400,
        )

        # Đủ 8 môn nhưng color_id vượt biên ngày → 400
        huge_slot = {
            "A1": 0, "A2": 0, "A3": 0, "A4": 0,
            "B1": 50000, "B2": 1, "B3": 1, "B4": 1,
        }
        self.assertEqual(
            self.client.post("/api/practice/save", json={"assignment": huge_slot}).status_code, 400
        )

        # Lịch tự xếp hợp lệ hoàn toàn → lưu với algorithm='manual', phân phòng và đặt làm lịch hiện hành.
        valid_manual = {
            "A1": 0, "A2": 0, "A3": 0, "A4": 0,
            "B1": 1, "B2": 1, "B3": 1, "B4": 1,
        }
        saved = self.client.post("/api/practice/save", json={"assignment": valid_manual})
        self.assertEqual(saved.status_code, 200)
        body = saved.json()
        self.assertEqual(body["algorithm"], "manual")
        self.assertEqual(body["metrics"]["colors_used"], 2)
        self.assertEqual(body["metrics"]["total_conflicts"], 0)
        self.assertTrue(body["metrics"]["is_valid"])
        self.assertEqual(len(body["nodes"]), 8)
        self.assertTrue(all(len(n["room_ids"]) >= 1 for n in body["nodes"]))

        # Kiểm tra đã commit ngay xuống SQLite trước khi trả HTTP 200.
        check_conn = sqlite3.connect(self._db_path)
        try:
            row = check_conn.execute(
                "SELECT algorithm, colors_used, is_valid FROM algorithm_runs WHERE run_id = ?",
                (body["run_id"],),
            ).fetchone()
            self.assertEqual(row, ("manual", 2, 1))
            active_run = check_conn.execute(
                "SELECT active_run_id FROM app_state WHERE id = 1"
            ).fetchone()
            self.assertEqual(active_run, (body["run_id"],))
        finally:
            check_conn.close()

        # GET /api/graph và GET /api/schedule phản ánh ngay lịch thủ công vừa lưu.
        graph_res = self.client.get("/api/graph?dataset_id=counterexample")
        self.assertEqual(graph_res.status_code, 200)
        self.assertEqual(graph_res.json()["algorithm"], "manual")

        sched_res = self.client.get("/api/schedule?dataset_id=counterexample")
        self.assertEqual(sched_res.status_code, 200)
        self.assertEqual(sched_res.json()["run_id"], body["run_id"])
        self.assertEqual(len(sched_res.json()["slots"]), 2)

        # Nếu max_slots = 1 trong cấu hình → lưu vẫn thành công nhưng is_valid = False (đồng bộ run_service).
        cfg["max_slots"] = 1
        self.assertEqual(
            self.client.put("/api/config?dataset_id=counterexample", json=cfg).status_code, 200
        )
        over_limit = self.client.post("/api/practice/save", json={"assignment": valid_manual})
        self.assertEqual(over_limit.status_code, 200)
        self.assertFalse(over_limit.json()["metrics"]["is_valid"])


if __name__ == "__main__":
    unittest.main()
