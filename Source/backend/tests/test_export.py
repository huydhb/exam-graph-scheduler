"""Kiểm thử chức năng F09 – Xuất thời khóa biểu và danh sách phòng ra Excel (app/io/excel_writer.py)."""

from __future__ import annotations

import io
import sqlite3
import unittest

from openpyxl import load_workbook

from app.io.excel_reader import parse_import_files
from app.io.excel_writer import (
    DEFAULT_EXPORT_FILENAME,
    ROSTER_HEADERS,
    SCHEDULE_HEADERS,
    SHEET_ROOM_ROSTER,
    SHEET_SCHEDULE,
    UNASSIGNED_ROOM_LABEL,
    XLSX_MEDIA_TYPE,
    RoomRosterRow,
    ScheduleExportRow,
    build_schedule_workbook_bytes,
    export_schedule_from_db,
)
from app.repositories import config_repo, dataset_repo
from app.repositories.db import init_schema
from app.services import run_service
from app.services.common import DomainValidationError, NotFoundError
from scripts.generate_datasets import DATASETS_DIR


class ExcelWriterTests(unittest.TestCase):
    def test_build_workbook_sheets_vietnamese_sorting_and_stt_reset(self) -> None:
        schedule_rows = [
            ScheduleExportRow(
                date="2026-12-14",
                color_id=1,
                start="09:45",
                end="11:45",
                subject_id="LTDT",
                subject_name="Lý thuyết đồ thị",
                room_id="B1-101",
                student_count=2,
            ),
            # Cùng một môn CTDL chia 2 phòng ở Ca 1
            ScheduleExportRow(
                date="2026-12-14",
                color_id=0,
                start="07:30",
                end="09:30",
                subject_id="CTDL",
                subject_name="Cấu trúc dữ liệu và giải thuật",
                room_id="A1-102",
                student_count=1,
            ),
            ScheduleExportRow(
                date="2026-12-14",
                color_id=0,
                start="07:30",
                end="09:30",
                subject_id="CTDL",
                subject_name="Cấu trúc dữ liệu và giải thuật",
                room_id="A1-101",
                student_count=2,
            ),
        ]
        roster_rows = [
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "A1-101", "CTDL", "Cấu trúc dữ liệu và giải thuật", "0002", "Trần Thị Bình"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "A1-101", "CTDL", "Cấu trúc dữ liệu và giải thuật", "0001", "Nguyễn Văn An"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "A1-102", "CTDL", "Cấu trúc dữ liệu và giải thuật", "0003", "Lê Hoàng Quân"),
            RoomRosterRow("2026-12-14", 1, "09:45", "11:45", "B1-101", "LTDT", "Lý thuyết đồ thị", "0002", "Trần Thị Bình"),
            RoomRosterRow("2026-12-14", 1, "09:45", "11:45", "B1-101", "LTDT", "Lý thuyết đồ thị", "0001", "Nguyễn Văn An"),
        ]

        exported = build_schedule_workbook_bytes(
            schedule_rows, roster_rows, filename="lich-thi-small.xlsx"
        )
        self.assertEqual(exported.filename, "lich-thi-small.xlsx")
        self.assertEqual(exported.media_type, XLSX_MEDIA_TYPE)
        self.assertEqual(exported.subject_count, 2)  # CTDL và LTDT (CTDL chia 2 phòng vẫn tính 1 môn)
        self.assertEqual(exported.schedule_rows, 3)
        self.assertEqual(exported.roster_rows, 5)

        wb = load_workbook(io.BytesIO(exported.content), data_only=False)
        try:
            self.assertEqual(wb.sheetnames, [SHEET_SCHEDULE, SHEET_ROOM_ROSTER])

            ws_sched = wb[SHEET_SCHEDULE]
            sched_values = [list(r) for r in ws_sched.iter_rows(values_only=True)]
            self.assertEqual(sched_values[0], SCHEDULE_HEADERS)
            # Đã sắp xếp tăng dần theo Ca (color_id) rồi Mã phòng
            self.assertEqual(
                sched_values[1:],
                [
                    ["2026-12-14", "Ca 1", "07:30 - 09:30", "CTDL", "Cấu trúc dữ liệu và giải thuật", "A1-101", 2],
                    ["2026-12-14", "Ca 1", "07:30 - 09:30", "CTDL", "Cấu trúc dữ liệu và giải thuật", "A1-102", 1],
                    ["2026-12-14", "Ca 2", "09:45 - 11:45", "LTDT", "Lý thuyết đồ thị", "B1-101", 2],
                ],
            )

            ws_roster = wb[SHEET_ROOM_ROSTER]
            roster_values = [list(r) for r in ws_roster.iter_rows(values_only=True)]
            self.assertEqual(roster_values[0], ROSTER_HEADERS)
            # STT đánh lại từ 1 cho từng nhóm (Ca, Phòng, Môn), MSSV giữ nguyên số 0 đầu ("0001")
            self.assertEqual(
                [(r[1], r[3], r[4], r[6], r[7], r[8]) for r in roster_values[1:]],
                [
                    ("Ca 1", "A1-101", "CTDL", 1, "0001", "Nguyễn Văn An"),
                    ("Ca 1", "A1-101", "CTDL", 2, "0002", "Trần Thị Bình"),
                    ("Ca 1", "A1-102", "CTDL", 1, "0003", "Lê Hoàng Quân"),
                    ("Ca 2", "B1-101", "LTDT", 1, "0001", "Nguyễn Văn An"),
                    ("Ca 2", "B1-101", "LTDT", 2, "0002", "Trần Thị Bình"),
                ],
            )
            # Kiểm tra kiểu chuỗi của MSSV để không mất số 0 ở đầu
            self.assertEqual(ws_roster["H2"].data_type, "s")
        finally:
            wb.close()

    def test_formula_injection_cells_are_prefixed_with_apostrophe(self) -> None:
        """File 06 mục 4: mọi ô văn bản bắt đầu bằng =, +, -, @, \\t, \\n được thêm tiền tố `'`."""
        schedule_rows = [
            ScheduleExportRow("2026-12-14", 0, "07:30", "09:30", "CTDL", "=SUM(A1:A2)", "+A1", 2),
        ]
        roster_rows = [
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "+A1", "CTDL", "=SUM(A1:A2)", "SV0001", "=CMD|' /C calc'!A0"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "+A1", "CTDL", "=SUM(A1:A2)", "SV0002", " \t-2+3"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "+A1", "CTDL", "=SUM(A1:A2)", "SV0003", "@HYPERLINK(\"x\")"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "+A1", "CTDL", "=SUM(A1:A2)", "SV0004", "\x07=CMD|calc"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "+A1", "CTDL", "=SUM(A1:A2)", "SV0005", "Toán - Tin"),
        ]

        exported = build_schedule_workbook_bytes(schedule_rows, roster_rows)
        wb = load_workbook(io.BytesIO(exported.content), data_only=False)
        try:
            ws_sched = wb[SHEET_SCHEDULE]
            self.assertEqual(ws_sched["E2"].value, "'=SUM(A1:A2)")
            self.assertEqual(ws_sched["E2"].data_type, "s")
            self.assertEqual(ws_sched["F2"].value, "'+A1")
            self.assertEqual(ws_sched["F2"].data_type, "s")

            ws_roster = wb[SHEET_ROOM_ROSTER]
            self.assertEqual(ws_roster["I2"].value, "'=CMD|' /C calc'!A0")
            self.assertEqual(ws_roster["I2"].data_type, "s")
            self.assertEqual(ws_roster["I3"].value, "' \t-2+3")
            self.assertEqual(ws_roster["I3"].data_type, "s")
            self.assertEqual(ws_roster["I4"].value, "'@HYPERLINK(\"x\")")
            self.assertEqual(ws_roster["I4"].data_type, "s")
            # Ký tự điều khiển XML (\x07) bị loại bỏ trước, rồi vẫn chặn công thức '=CMD|calc'
            self.assertEqual(ws_roster["I5"].value, "'=CMD|calc")
            self.assertEqual(ws_roster["I5"].data_type, "s")
            # Dấu '-' ở giữa không bị thêm dấu nháy
            self.assertEqual(ws_roster["I6"].value, "Toán - Tin")
        finally:
            wb.close()

    def test_empty_schedule_exports_valid_two_sheet_workbook(self) -> None:
        exported = build_schedule_workbook_bytes([], [])
        self.assertEqual(exported.subject_count, 0)
        self.assertEqual(exported.schedule_rows, 0)
        self.assertEqual(exported.roster_rows, 0)
        wb = load_workbook(io.BytesIO(exported.content), data_only=False)
        try:
            self.assertEqual(wb.sheetnames, [SHEET_SCHEDULE, SHEET_ROOM_ROSTER])
            self.assertEqual([list(r) for r in wb[SHEET_SCHEDULE].iter_rows(values_only=True)], [SCHEDULE_HEADERS])
            self.assertEqual([list(r) for r in wb[SHEET_ROOM_ROSTER].iter_rows(values_only=True)], [ROSTER_HEADERS])
        finally:
            wb.close()

    def test_shortage_rows_and_unsafe_filename_sanitization(self) -> None:
        schedule_rows = [
            ScheduleExportRow("2026-12-14", 0, "07:30", "09:30", "CTDL", "Cấu trúc dữ liệu", None, 2),
            ScheduleExportRow("2026-12-14", 0, "07:30", "09:30", "CTDL", "Cấu trúc dữ liệu", "A1-101", 1),
        ]
        roster_rows = [
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", None, "CTDL", "Cấu trúc dữ liệu", "SV0002", None),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", None, "CTDL", "Cấu trúc dữ liệu", "SV0003", "Phạm Gia Hiếu"),
            RoomRosterRow("2026-12-14", 0, "07:30", "09:30", "A1-101", "CTDL", "Cấu trúc dữ liệu", "SV0001", "Nguyễn An"),
        ]

        exported = build_schedule_workbook_bytes(
            schedule_rows, roster_rows, filename='../../evil"\r\nX:1.xlsx'
        )
        self.assertEqual(exported.filename, DEFAULT_EXPORT_FILENAME)

        wb = load_workbook(io.BytesIO(exported.content), data_only=False)
        try:
            ws_sched = wb[SHEET_SCHEDULE]
            # Phòng hợp lệ đứng trước, dòng thiếu phòng (None) đứng sau và hiển thị nhãn rõ ràng
            self.assertEqual(ws_sched["F2"].value, "A1-101")
            self.assertEqual(ws_sched["F3"].value, UNASSIGNED_ROOM_LABEL)

            ws_roster = wb[SHEET_ROOM_ROSTER]
            self.assertEqual(ws_roster["D2"].value, "A1-101")
            self.assertEqual(ws_roster["D3"].value, UNASSIGNED_ROOM_LABEL)
            self.assertEqual(ws_roster["I3"].value or "", "")  # full_name None -> chuỗi rỗng
            self.assertEqual(ws_roster["G3"].value, 1)
            self.assertEqual(ws_roster["G4"].value, 2)
        finally:
            wb.close()

    def test_export_from_sqlite_after_real_dataset_import_and_dsatur_run(self) -> None:
        """Tích hợp đầu-cuối: nạp counterexample/dataset.xlsx -> chạy DSATUR -> xuất Excel từ SQLite."""
        parsed = parse_import_files(
            DATASETS_DIR / "counterexample" / "dataset.xlsx",
            dataset_id="counterexample",
        )
        self.assertTrue(parsed.result.can_use)

        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        try:
            init_schema(conn)
            dataset_repo.save_dataset(
                conn,
                dataset_id="counterexample",
                name="Bộ Bẫy (Crown)",
                source="sample",
                subjects=parsed.subjects,
                students=parsed.students,
                enrollments=parsed.enrollments,
                rooms=parsed.rooms,
            )
            dataset_repo.set_active_dataset(conn, "counterexample")
            conn.commit()

            # Chưa chạy thuật toán lần nào -> báo DomainValidationError
            with self.assertRaises(DomainValidationError):
                export_schedule_from_db(conn, dataset_id="counterexample")

            # Dataset không tồn tại -> NotFoundError
            with self.assertRaises(NotFoundError):
                export_schedule_from_db(conn, dataset_id="khong-ton-tai")

            run = run_service.execute_coloring_run(
                conn, algorithm="dsatur", dataset_id="counterexample"
            )
            exported = export_schedule_from_db(conn, dataset_id="counterexample", run_id=run.run_id)

            self.assertEqual(exported.filename, "lich-thi-counterexample.xlsx")
            self.assertEqual(exported.subject_count, 8)
            self.assertEqual(exported.roster_rows, len(parsed.enrollments))

            wb = load_workbook(io.BytesIO(exported.content), data_only=False)
            try:
                ws_sched = wb[SHEET_SCHEDULE]
                sched_rows = list(ws_sched.iter_rows(min_row=2, values_only=True))
                total_sv_sched = sum(int(r[6]) for r in sched_rows)
                self.assertEqual(total_sv_sched, len(parsed.enrollments))
                # DSATUR trên Crown dùng đúng 2 ca (Ca 1, Ca 2)
                self.assertEqual({r[1] for r in sched_rows}, {"Ca 1", "Ca 2"})

                ws_roster = wb[SHEET_ROOM_ROSTER]
                roster_rows = list(ws_roster.iter_rows(min_row=2, values_only=True))
                self.assertEqual(len(roster_rows), len(parsed.enrollments))
                # Mọi cặp (mssv, ma_mon) xuất hiện đúng 1 lần trong danh sách phòng
                exported_pairs = [(r[7], r[4]) for r in roster_rows]
                self.assertEqual(len(exported_pairs), len(set(exported_pairs)))
                self.assertEqual(set(exported_pairs), set(parsed.enrollments))
            finally:
                wb.close()

            # Thử trường hợp thiếu phòng: giảm còn 1 phòng sức chứa 5 chỗ rồi chạy lại
            cfg = config_repo.get_exam_config(conn, "counterexample")
            cfg.rooms = [cfg.rooms[0].model_copy(update={"capacity": 5})]
            config_repo.save_exam_config(conn, "counterexample", cfg)
            conn.commit()

            shortage_run = run_service.execute_coloring_run(
                conn, algorithm="dsatur", dataset_id="counterexample"
            )
            exported_shortage = export_schedule_from_db(
                conn, dataset_id="counterexample", run_id=shortage_run.run_id
            )
            # Không làm rơi sinh viên nào dù thiếu phòng
            self.assertEqual(exported_shortage.roster_rows, len(parsed.enrollments))
            wb_short = load_workbook(io.BytesIO(exported_shortage.content), data_only=False)
            try:
                rooms_col = [r[5] for r in wb_short[SHEET_SCHEDULE].iter_rows(min_row=2, values_only=True)]
                self.assertIn(UNASSIGNED_ROOM_LABEL, rooms_col)
            finally:
                wb_short.close()
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
