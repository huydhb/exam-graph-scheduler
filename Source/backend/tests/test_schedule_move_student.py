"""Kiểm thử tích hợp cho T10: kéo đổi ca (POST /api/schedule/move) và tra cứu MSSV (GET /api/students/{mssv}/schedule)."""

import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


class ScheduleMoveAndStudentTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._prev_env = os.environ.get("EXAMGRAPH_DB_PATH")
        os.environ["EXAMGRAPH_DB_PATH"] = str(Path(self._tmp.name) / "test_t10.db")
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        if self._prev_env is None:
            os.environ.pop("EXAMGRAPH_DB_PATH", None)
        else:
            os.environ["EXAMGRAPH_DB_PATH"] = self._prev_env
        self._tmp.cleanup()

    def test_move_detects_conflict_and_dry_run_does_not_mutate(self) -> None:
        # Bộ Bẫy: DSATUR xếp A1..A4 ở một ca, B1..B4 ở ca còn lại; A1 và B2 có 5 SV chung.
        run = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        ).json()
        colors = {n["id"]: n["color_id"] for n in run["nodes"]}
        target_slot = colors["B2"]
        self.assertNotEqual(colors["A1"], target_slot)

        # Kiểm tra thử chuyển A1 vào ca của B2 -> báo xung đột kèm đúng 6 MSSV chung (SV0009..SV0014).
        dry = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": target_slot, "dry_run": True, "force": False},
        )
        self.assertEqual(dry.status_code, 200)
        body = dry.json()
        self.assertFalse(body["ok"])
        conflict_b2 = next(c for c in body["conflicts"] if c["with"] == "B2")
        self.assertEqual(len(conflict_b2["student_ids"]), 6)

        # DB không bị thay đổi khi dry_run=True hoặc khi bị từ chối xung đột.
        graph = self.client.get("/api/graph?dataset_id=counterexample").json()
        a1_after = next(n for n in graph["nodes"] if n["id"] == "A1")
        self.assertEqual(a1_after["color_id"], colors["A1"])

    def test_move_force_saves_conflict_and_valid_move_reallocates_rooms(self) -> None:
        run = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        ).json()
        colors = {n["id"]: n["color_id"] for n in run["nodes"]}

        # Chuyển A1 sang ca mới trống (Ca 3, color_id = 2) -> hợp lệ, cập nhật DB và phân phòng sạch.
        ok_move = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 2, "dry_run": False, "force": False},
        )
        self.assertEqual(ok_move.status_code, 200)
        self.assertTrue(ok_move.json()["ok"])
        self.assertEqual(ok_move.json()["conflicts"], [])

        # Mở kết nối độc lập kiểm tra đã commit xong trước khi trả HTTP 200.
        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            row = conn.execute(
                "SELECT color_id FROM run_assignments WHERE run_id = ? AND subject_id = 'A1'",
                (run["run_id"],),
            ).fetchone()
        finally:
            conn.close()
        self.assertEqual(row[0], 2)

        # Ép giữ xung đột (force=True) chuyển A1 vào ca của B2 -> lưu lịch và đánh dấu is_valid=0, total_conflicts>0.
        forced = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": colors["B2"], "dry_run": False, "force": True},
        )
        self.assertEqual(forced.status_code, 200)
        self.assertTrue(forced.json()["ok"])
        self.assertGreater(len(forced.json()["conflicts"]), 0)

        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            metrics = conn.execute(
                "SELECT total_conflicts, is_valid FROM algorithm_runs WHERE run_id = ?",
                (run["run_id"],),
            ).fetchone()
        finally:
            conn.close()
        self.assertGreater(metrics[0], 0)
        self.assertEqual(metrics[1], 0)

    def test_move_rejects_locked_subject_with_http_400(self) -> None:
        first_subject = self.client.get("/api/graph?dataset_id=small").json()["nodes"][0]["id"]
        cfg = self.client.get("/api/config?dataset_id=small").json()
        cfg["fixed_assignments"] = [{"subject_id": first_subject, "color_id": 0}]
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)
        self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"})

        res = self.client.post(
            "/api/schedule/move?dataset_id=small",
            json={"subject_id": first_subject, "to_color": 3, "dry_run": False, "force": False},
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("khóa cố định", res.json()["detail"])

    def test_student_schedule_lookup_and_updates_after_move(self) -> None:
        # Chưa chạy lịch thi -> 404 báo rõ ràng.
        no_run = self.client.get("/api/students/SV0009/schedule?dataset_id=counterexample")
        self.assertEqual(no_run.status_code, 404)

        # MSSV không tồn tại -> 404 báo rõ ràng.
        self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"})
        missing = self.client.get("/api/students/KHONG_TON_TAI/schedule?dataset_id=counterexample")
        self.assertEqual(missing.status_code, 404)
        self.assertIn("Không tìm thấy sinh viên", missing.json()["detail"])

        # SV0009 học A1 và B2 -> trả đủ 2 môn, đúng phòng và giờ thi.
        ok = self.client.get("/api/students/SV0009/schedule?dataset_id=counterexample")
        self.assertEqual(ok.status_code, 200)
        data = ok.json()
        self.assertEqual(data["mssv"], "SV0009")
        self.assertEqual({e["subject_id"] for e in data["exams"]}, {"A1", "B2"})
        self.assertTrue(all(e["room_id"] is not None for e in data["exams"]))

        # Sau khi chuyển A1 sang Ca 4 (color_id = 3, sang ngày tiếp theo), lịch cá nhân của SV0009 tự cập nhật.
        self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 3, "dry_run": False, "force": False},
        )
        after = self.client.get("/api/students/SV0009/schedule?dataset_id=counterexample").json()
        a1_exam = next(e for e in after["exams"] if e["subject_id"] == "A1")
        self.assertEqual(a1_exam["color_id"], 3)
        self.assertEqual(a1_exam["date"], "2026-12-15")
        self.assertIsNotNone(a1_exam["room_id"])

    def test_valid_dry_run_does_not_mutate_db_and_reports_heavy_students(self) -> None:
        run = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        ).json()
        # DSATUR xếp A1 (ca 0) và B2 (ca 1) cùng ngày 2026-12-14 -> SV0009 thi 2 môn/ngày (>= max_exams_per_day = 2).
        # Chuyển thử A1 sang Ca 4 (color_id = 3, ngày 2026-12-15) với dry_run = True:
        # phải trả ok = True, SV0009 không còn trong heavy_students, và DB vẫn giữ nguyên A1 ở ca cũ.
        old_color = next(n["color_id"] for n in run["nodes"] if n["id"] == "A1")
        dry_ok = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 3, "dry_run": True, "force": False},
        )
        self.assertEqual(dry_ok.status_code, 200)
        dry_body = dry_ok.json()
        self.assertTrue(dry_body["ok"])
        self.assertEqual(dry_body["conflicts"], [])
        self.assertFalse(any(h["mssv"] == "SV0009" for h in dry_body["heavy_students"]))

        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            stored = conn.execute(
                "SELECT color_id FROM run_assignments WHERE run_id = ? AND subject_id = 'A1'",
                (run["run_id"],),
            ).fetchone()
        finally:
            conn.close()
        self.assertEqual(stored[0], old_color)

        # Lưu thật sang ngày 2026-12-15 (hết thi dồn), rồi chuyển ngược về Ca 3 ngày 2026-12-14 (phát sinh thi dồn).
        commit_off = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 3, "dry_run": False, "force": False},
        ).json()
        self.assertFalse(any(h["mssv"] == "SV0009" for h in commit_off["heavy_students"]))

        commit_on = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 2, "dry_run": False, "force": False},
        ).json()
        self.assertTrue(any(h["mssv"] == "SV0009" and h["date"] == "2026-12-14" for h in commit_on["heavy_students"]))

    def test_move_to_color_out_of_date_range_and_exceeding_max_slots(self) -> None:
        run = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        ).json()

        # to_color quá lớn vượt phạm vi tính ngày -> HTTP 400 (không 500).
        huge = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 50000, "dry_run": True, "force": False},
        )
        self.assertEqual(huge.status_code, 400)

        # Chuyển sang to_color >= max_slots (mặc định max_slots = 6) -> is_valid trong DB chuyển về 0.
        over_k = self.client.post(
            "/api/schedule/move?dataset_id=counterexample",
            json={"subject_id": "A1", "to_color": 6, "dry_run": False, "force": False},
        )
        self.assertEqual(over_k.status_code, 200)
        conn = sqlite3.connect(os.environ["EXAMGRAPH_DB_PATH"])
        try:
            is_valid = conn.execute(
                "SELECT is_valid FROM algorithm_runs WHERE run_id = ?", (run["run_id"],)
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(is_valid, 0)

    def test_student_schedule_isolates_by_run_id_and_handles_missing_room(self) -> None:
        # Tạo 2 lần chạy khác nhau trên cùng dataset: run1 (DSATUR: 2 ca) và run2 (WP: 4 ca).
        run1 = self.client.post(
            "/api/runs", json={"algorithm": "dsatur", "dataset_id": "counterexample"}
        ).json()
        run2 = self.client.post(
            "/api/runs", json={"algorithm": "welsh_powell", "dataset_id": "counterexample"}
        ).json()
        # Chuyển A1 ở run2 sang Ca 5 (color_id = 4) để tạo khác biệt rõ rệt với run1.
        self.client.post(
            f"/api/schedule/move?dataset_id=counterexample&run_id={run2['run_id']}",
            json={"subject_id": "A1", "to_color": 4, "dry_run": False, "force": False},
        )
        s1 = self.client.get(
            f"/api/students/SV0009/schedule?dataset_id=counterexample&run_id={run1['run_id']}"
        ).json()
        s2 = self.client.get(
            f"/api/students/SV0009/schedule?dataset_id=counterexample&run_id={run2['run_id']}"
        ).json()
        c1 = next(e["color_id"] for e in s1["exams"] if e["subject_id"] == "A1")
        c2 = next(e["color_id"] for e in s2["exams"] if e["subject_id"] == "A1")
        self.assertNotEqual(c1, c2)
        self.assertEqual(c2, 4)

        # Tắt hết phòng rồi phân phòng lại -> sinh viên tra cứu vẫn ra đủ môn nhưng room_id = None.
        cfg = self.client.get("/api/config?dataset_id=counterexample").json()
        for r in cfg["rooms"]:
            r["active"] = False
        self.assertEqual(self.client.put("/api/config?dataset_id=counterexample", json=cfg).status_code, 200)
        unseated = self.client.get(
            f"/api/students/SV0009/schedule?dataset_id=counterexample&run_id={run2['run_id']}"
        ).json()
        self.assertTrue(all(e["room_id"] is None for e in unseated["exams"]))

    def test_move_edge_errors_no_run_and_unknown_subject(self) -> None:
        # Chưa có lần chạy nào -> HTTP 400.
        first_subject = self.client.get("/api/graph?dataset_id=small").json()["nodes"][0]["id"]
        no_run = self.client.post(
            "/api/schedule/move?dataset_id=small",
            json={"subject_id": first_subject, "to_color": 0, "dry_run": True, "force": False},
        )
        self.assertEqual(no_run.status_code, 400)

        # Đã có lần chạy nhưng subject_id không tồn tại -> HTTP 404.
        self.client.post("/api/runs", json={"algorithm": "dsatur", "dataset_id": "small"})
        missing = self.client.post(
            "/api/schedule/move?dataset_id=small",
            json={"subject_id": "KHONG_CO", "to_color": 0, "dry_run": True, "force": False},
        )
        self.assertEqual(missing.status_code, 404)


if __name__ == "__main__":
    unittest.main()
