"""Kiểm thử tích hợp cho POST /api/datasets/import (F01), GET /api/export/excel (F09) và seed_data từ 4 file .xlsx chính thức."""

import io
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.io.excel_reader import MAX_IMPORT_FILE_BYTES
from app.io.excel_writer import SHEET_ROOM_ROSTER, SHEET_SCHEDULE, XLSX_MEDIA_TYPE
from app.main import app

DATASETS_DIR = Path(__file__).resolve().parents[2] / "datasets"


class ExcelApiAndOfficialSeedTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._db_path = Path(self._tmp.name) / "test_excel_api.db"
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

    def test_official_xlsx_seed_matches_table_4_2_metrics(self) -> None:
        samples = {item["dataset_id"]: item for item in self.client.get("/api/datasets/samples").json()}
        self.assertEqual(
            (samples["small"]["subjects"], samples["small"]["students"], samples["small"]["edges"]),
            (10, 100, 18),
        )
        self.assertEqual(
            (samples["medium"]["subjects"], samples["medium"]["students"], samples["medium"]["edges"]),
            (40, 800, 237),
        )
        self.assertEqual(
            (samples["large"]["subjects"], samples["large"]["students"], samples["large"]["edges"]),
            (150, 3000, 3355),
        )
        self.assertEqual(
            (
                samples["counterexample"]["subjects"],
                samples["counterexample"]["students"],
                samples["counterexample"]["edges"],
            ),
            (8, 80, 12),
        )

        # Kiểm chứng bộ Vừa đạt đúng WP = 9 ca, DSATUR = 8 ca như Bảng 4.2.
        bench = self.client.get("/api/benchmark?dataset_id=medium")
        self.assertEqual(bench.status_code, 200)
        by_algo = {r["algorithm"]: r for r in bench.json()["results"]}
        self.assertEqual(by_algo["welsh_powell"]["colors_used"], 9)
        self.assertEqual(by_algo["dsatur"]["colors_used"], 8)

    def test_import_valid_xlsx_persists_without_activating_until_confirmed(self) -> None:
        template_bytes = (DATASETS_DIR / "templates" / "mau_nhap_lieu.xlsx").read_bytes()
        res = self.client.post(
            "/api/datasets/import",
            files={"file": ("mau_nhap_lieu.xlsx", template_bytes, XLSX_MEDIA_TYPE)},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["can_use"])
        self.assertEqual(body["errors"], [])
        self.assertGreater(body["summary"]["enrollments"], 0)
        self.assertGreater(body["summary"]["rooms"], 0)
        ds_id = body["dataset_id"]

        # Đã commit xuống SQLite trước HTTP 200, nhưng app_state vẫn giữ bộ mặc định 'small'.
        conn = sqlite3.connect(self._db_path)
        try:
            saved = conn.execute(
                "SELECT source FROM datasets WHERE dataset_id = ?", (ds_id,)
            ).fetchone()
            active = conn.execute("SELECT active_dataset_id FROM app_state WHERE id = 1").fetchone()
        finally:
            conn.close()
        self.assertEqual(saved, ("upload",))
        self.assertEqual(active, ("small",))

        # Người dùng bấm "Dùng bộ dữ liệu này" -> kích hoạt và chạy DSATUR thành công.
        act = self.client.post(f"/api/datasets/{ds_id}/activate")
        self.assertEqual(act.status_code, 200)
        run = self.client.post("/api/runs", json={"algorithm": "dsatur"})
        self.assertEqual(run.status_code, 200)
        self.assertTrue(run.json()["metrics"]["is_valid"])

    def test_import_csv_without_rooms_inherits_active_f11_rooms(self) -> None:
        # Bộ hiện hành là 'small' (6 phòng); tắt 1 phòng để kiểm tra kế thừa đúng cả trạng thái active.
        cfg = self.client.get("/api/config?dataset_id=small").json()
        disabled_room_id = cfg["rooms"][0]["room_id"]
        cfg["rooms"][0]["active"] = False
        self.assertEqual(self.client.put("/api/config?dataset_id=small", json=cfg).status_code, 200)

        reg_csv = (
            "mssv,ho_ten,ma_mon,ten_mon\n"
            "SV101,Nguyễn An,ctdl,Cấu trúc dữ liệu\n"
            "SV101,Nguyễn An,ltdt,Lý thuyết đồ thị\n"
            "SV102,Trần Bình,ctdl,Cấu trúc dữ liệu\n"
        ).encode("utf-8")
        res = self.client.post(
            "/api/datasets/import",
            files={"file": ("dang_ky.csv", reg_csv, "text/csv")},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["can_use"])
        self.assertEqual(body["summary"]["rooms"], len(cfg["rooms"]))

        uploaded_cfg = self.client.get(f"/api/config?dataset_id={body['dataset_id']}").json()
        self.assertEqual(len(uploaded_cfg["rooms"]), len(cfg["rooms"]))
        inherited_disabled = next(
            r for r in uploaded_cfg["rooms"] if r["room_id"] == disabled_room_id
        )
        self.assertFalse(inherited_disabled["active"])

        # Kèm rooms_file riêng thì dùng danh sách phòng từ rooms_file.
        rooms_csv = b"ma_phong,suc_chua,toa_nha\nP901,45,C\nP902,60,C\n"
        res_with_rooms = self.client.post(
            "/api/datasets/import",
            files={
                "file": ("dang_ky.csv", reg_csv, "text/csv"),
                "rooms_file": ("phong.csv", rooms_csv, "text/csv"),
            },
        )
        self.assertEqual(res_with_rooms.status_code, 200)
        self.assertTrue(res_with_rooms.json()["can_use"])
        self.assertEqual(res_with_rooms.json()["summary"]["rooms"], 2)

    def test_import_invalid_or_oversized_file_not_persisted(self) -> None:
        bad_csv = b"mssv,ho_ten,ma_mon,ten_mon\nSV01,=CMD|calc,CTDL,Test\n"
        res = self.client.post(
            "/api/datasets/import",
            files={"file": ("bad.csv", bad_csv, "text/csv")},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertFalse(body["can_use"])
        self.assertGreater(len(body["errors"]), 0)
        # Không lưu bộ lỗi xuống SQLite -> kích hoạt phải trả 404.
        self.assertEqual(
            self.client.post(f"/api/datasets/{body['dataset_id']}/activate").status_code, 404
        )

        # File vượt 5 MB -> trả can_use=False với thông báo giới hạn dung lượng.
        too_big = b"a" * (MAX_IMPORT_FILE_BYTES + 10)
        big_res = self.client.post(
            "/api/datasets/import",
            files={"file": ("huge.csv", too_big, "text/csv")},
        )
        self.assertEqual(big_res.status_code, 200)
        self.assertFalse(big_res.json()["can_use"])
        self.assertIn("5 MB", big_res.json()["errors"][0]["message"])

    def test_export_excel_endpoint_headers_and_workbook_contents(self) -> None:
        # Chưa chạy thuật toán -> HTTP 400.
        no_run = self.client.get("/api/export/excel?dataset_id=counterexample")
        self.assertEqual(no_run.status_code, 400)

        # Dataset không tồn tại -> HTTP 404.
        missing = self.client.get("/api/export/excel?dataset_id=khong-ton-tai")
        self.assertEqual(missing.status_code, 404)

        # Chạy DSATUR trên Bộ Bẫy rồi xuất Excel -> HTTP 200 + đúng header + mở được 2 sheet bằng openpyxl.
        self.assertEqual(
            self.client.post("/api/datasets/counterexample/activate").status_code, 200
        )
        self.assertEqual(
            self.client.post("/api/runs", json={"algorithm": "dsatur"}).status_code, 200
        )

        exp = self.client.get("/api/export/excel")
        self.assertEqual(exp.status_code, 200)
        self.assertEqual(exp.headers["content-type"], XLSX_MEDIA_TYPE)
        self.assertEqual(
            exp.headers["content-disposition"],
            'attachment; filename="lich-thi-counterexample.xlsx"',
        )
        self.assertEqual(exp.headers["x-subject-count"], "8")

        wb = load_workbook(io.BytesIO(exp.content), read_only=True)
        try:
            self.assertEqual(wb.sheetnames, [SHEET_SCHEDULE, SHEET_ROOM_ROSTER])
            sched_rows = list(wb[SHEET_SCHEDULE].iter_rows(values_only=True))
            roster_rows = list(wb[SHEET_ROOM_ROSTER].iter_rows(values_only=True))
        finally:
            wb.close()
        self.assertEqual(len(sched_rows) - 1, 8)   # 8 môn, mỗi môn 1 phòng trên Bộ Bẫy
        self.assertEqual(len(roster_rows) - 1, 152)  # 152 lượt đăng ký trên Bộ Bẫy

    def test_import_prunes_old_inactive_uploads_but_preserves_active_and_latest_five(self) -> None:
        reg_csv = b"mssv,ma_mon\nSV01,CTDL\nSV02,LTDT\n"
        uploaded_ids: list[str] = []
        for idx in range(7):
            res = self.client.post(
                "/api/datasets/import",
                files={"file": (f"dot_{idx}.csv", reg_csv, "text/csv")},
            )
            self.assertEqual(res.status_code, 200)
            self.assertTrue(res.json()["can_use"])
            ds_id = res.json()["dataset_id"]
            uploaded_ids.append(ds_id)
            # Kích hoạt bản upload đầu tiên để kiểm chứng cơ chế dọn không bao giờ xóa bộ đang dùng.
            if idx == 0:
                self.assertEqual(
                    self.client.post(f"/api/datasets/{ds_id}/activate").status_code, 200
                )

        # Tổng cộng 7 lần upload: giữ bản đầu (đang kích hoạt) + 5 bản mới nhất (uploaded_ids[2..6]);
        # bản mồ côi uploaded_ids[1] phải bị xóa sạch khỏi SQLite.
        conn = sqlite3.connect(self._db_path)
        try:
            remaining = {
                row[0]
                for row in conn.execute(
                    "SELECT dataset_id FROM datasets WHERE source = 'upload'"
                ).fetchall()
            }
        finally:
            conn.close()

        expected = {uploaded_ids[0], *uploaded_ids[-5:]}
        self.assertEqual(remaining, expected)
        self.assertNotIn(uploaded_ids[1], remaining)
        self.assertEqual(
            self.client.post(f"/api/datasets/{uploaded_ids[1]}/activate").status_code, 404
        )

    def test_active_dataset_endpoint_tracks_sample_and_uploaded_datasets(self) -> None:
        # Mặc định ban đầu là bộ Nhỏ (small).
        initial = self.client.get("/api/datasets/active")
        self.assertEqual(initial.status_code, 200)
        self.assertEqual(
            initial.json(),
            {
                "dataset_id": "small",
                "name": "Bộ Nhỏ",
                "source": "sample",
                "subjects": 10,
                "students": 100,
                "edges": 18,
                "rooms": 6,
            },
        )

        # Chuyển sang Bộ Bẫy (counterexample).
        self.assertEqual(
            self.client.post("/api/datasets/counterexample/activate").status_code, 200
        )
        trap = self.client.get("/api/datasets/active")
        self.assertEqual(trap.status_code, 200)
        self.assertEqual(
            (
                trap.json()["dataset_id"],
                trap.json()["source"],
                trap.json()["subjects"],
                trap.json()["students"],
                trap.json()["edges"],
            ),
            ("counterexample", "sample", 8, 80, 12),
        )

        # Nhập và kích hoạt file Excel mẫu -> source='upload' với số liệu tương ứng.
        template_bytes = (DATASETS_DIR / "templates" / "mau_nhap_lieu.xlsx").read_bytes()
        imp = self.client.post(
            "/api/datasets/import",
            files={"file": ("mau_nhap_lieu.xlsx", template_bytes, XLSX_MEDIA_TYPE)},
        )
        self.assertEqual(imp.status_code, 200)
        imp_body = imp.json()
        self.assertTrue(imp_body["can_use"])
        ds_id = imp_body["dataset_id"]

        self.assertEqual(self.client.post(f"/api/datasets/{ds_id}/activate").status_code, 200)
        uploaded = self.client.get("/api/datasets/active")
        self.assertEqual(uploaded.status_code, 200)
        self.assertEqual(uploaded.json()["dataset_id"], ds_id)
        self.assertEqual(uploaded.json()["source"], "upload")
        self.assertEqual(uploaded.json()["subjects"], imp_body["summary"]["subjects"])
        self.assertEqual(uploaded.json()["students"], imp_body["summary"]["students"])
        self.assertEqual(uploaded.json()["rooms"], imp_body["summary"]["rooms"])


if __name__ == "__main__":
    unittest.main()
