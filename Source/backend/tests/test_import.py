"""Kiểm thử chức năng F01 – Đọc, kiểm tra và làm sạch file Excel/CSV (app/io/excel_reader.py)."""

from __future__ import annotations

import io
import re
import sqlite3
import unittest

from openpyxl import Workbook

from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import build_graph
from app.algorithms.welsh_powell import welsh_powell
from app.io.excel_reader import (
    MAX_IMPORT_FILE_BYTES,
    is_formula_cell,
    parse_import_bytes,
    parse_import_files,
    sanitize_excel_text,
)
from app.repositories import dataset_repo
from app.repositories.db import init_schema
from scripts.generate_datasets import DATASETS_DIR


def _make_xlsx_bytes(sheets: dict[str, list[list[object]]]) -> bytes:
    """Tạo file .xlsx trong bộ nhớ từ từ điển {ten_sheet: [cac_dong]}."""
    wb = Workbook()
    first = True
    for sheet_name, rows in sheets.items():
        ws = wb.active if first else wb.create_sheet(title=sheet_name)
        ws.title = sheet_name
        first = False
        for row in rows:
            ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


class ExcelReaderTests(unittest.TestCase):
    # ------------------------------------------------------------------
    # 1. Trường hợp hợp lệ (.xlsx, .csv UTF-8/BOM, không kèm rooms_file)
    # ------------------------------------------------------------------
    def test_valid_xlsx_with_vietnamese_normalization_and_numeric_mssv(self):
        xlsx = _make_xlsx_bytes(
            {
                "dang_ky": [
                    ["mssv", "ho_ten", "ma_mon", "ten_mon"],
                    [5210100001, "Nguyễn Văn An", " ctdl ", "Cấu trúc dữ liệu"],
                    [5210100001.0, "Nguyễn Văn An", "lt dt", "Lý thuyết đồ thị"],
                    ["SV0002", "Trần Thị Bình", "CTDL", "Tên thứ hai bị bỏ qua"],
                    ["SV0002", "Trần Thị Bình", "CSDL", "Cơ sở dữ liệu"],
                ],
                "phong": [
                    ["ma_phong", "suc_chua", "toa_nha"],
                    ["A2-201", 60, "A2"],
                    ["B1-101", 45.0, "B1"],
                ],
            }
        )
        parsed = parse_import_bytes(xlsx, "dang_ky_thi.xlsx", dataset_id="upload-01")
        res = parsed.result

        self.assertTrue(res.can_use)
        self.assertEqual(res.errors, [])
        self.assertEqual(res.dataset_id, "upload-01")
        self.assertEqual(res.summary.students, 2)
        self.assertEqual(res.summary.subjects, 3)
        self.assertEqual(res.summary.enrollments, 4)
        self.assertEqual(res.summary.rooms, 2)

        # Kiểm tra chuẩn hóa mã môn, giữ tên đầu tiên gặp và giữ đúng input_order
        self.assertEqual(
            parsed.subjects,
            [
                ("CTDL", "Cấu trúc dữ liệu"),
                ("LTDT", "Lý thuyết đồ thị"),
                ("CSDL", "Cơ sở dữ liệu"),
            ],
        )
        # MSSV dạng số nguyên/float tròn không bị dính đuôi ".0"
        self.assertEqual(
            parsed.students,
            [("5210100001", "Nguyễn Văn An"), ("SV0002", "Trần Thị Bình")],
        )
        self.assertEqual(parsed.rooms, [("A2-201", 60, "A2"), ("B1-101", 45, "B1")])
        self.assertEqual(res.preview[0].result, "normalized")
        self.assertEqual(res.preview[1].result, "normalized")
        self.assertEqual(res.preview[2].result, "valid")
        self.assertEqual(len(res.warnings), 1)
        self.assertIn("chuẩn hóa 2 mã môn", res.warnings[0].message)

    def test_valid_csv_utf8_bom_and_optional_rooms_file(self):
        reg_csv = (
            "\ufeffmssv,ho_ten,ma_mon,ten_mon\r\n"
            "SV0001,Nguyễn Văn An,CTDL,Cấu trúc dữ liệu\r\n"
            "SV0002,Trần Thị Bình,LTDT,Lý thuyết đồ thị\r\n"
        ).encode("utf-8")

        # CSV không kèm file phòng vẫn hợp lệ (F01: giữ danh sách phòng hiện có trong F11)
        parsed = parse_import_bytes(reg_csv, "dang_ky.csv")
        self.assertTrue(parsed.result.can_use)
        self.assertEqual(parsed.result.errors, [])
        self.assertEqual(parsed.result.summary.students, 2)
        self.assertEqual(parsed.result.summary.subjects, 2)
        self.assertEqual(parsed.result.summary.rooms, 0)
        self.assertEqual(parsed.rooms, [])

        # CSV kèm file phòng dùng dấu chấm phẩy `;`
        rooms_csv = "ma_phong;suc_chua;toa_nha\nA1-101;50;A1\nB2-202;40;\n".encode("utf-8")
        parsed_with_rooms = parse_import_bytes(
            reg_csv,
            "dang_ky.csv",
            rooms_bytes=rooms_csv,
            rooms_filename="phong.csv",
        )
        self.assertTrue(parsed_with_rooms.result.can_use)
        self.assertEqual(parsed_with_rooms.result.summary.rooms, 2)
        self.assertEqual(
            parsed_with_rooms.rooms,
            [("A1-101", 50, "A1"), ("B2-202", 40, None)],
        )

    def test_optional_columns_can_be_omitted(self):
        reg_csv = "mssv,ma_mon\nSV0001,CTDL\nSV0002,LTDT\n".encode("utf-8")
        rooms_csv = "ma_phong,suc_chua\nA1-101,50\n".encode("utf-8")
        parsed = parse_import_bytes(
            reg_csv, "dang_ky.csv", rooms_bytes=rooms_csv, rooms_filename="phong.csv"
        )
        self.assertTrue(parsed.result.can_use)
        self.assertEqual(parsed.subjects, [("CTDL", "CTDL"), ("LTDT", "LTDT")])
        self.assertEqual(parsed.students, [("SV0001", None), ("SV0002", None)])
        self.assertEqual(parsed.rooms, [("A1-101", 50, None)])

    # ------------------------------------------------------------------
    # 2. Trường hợp thiếu cột / thiếu sheet
    # ------------------------------------------------------------------
    def test_missing_required_columns_and_missing_sheets(self):
        # Thiếu cột ma_mon trong CSV đăng ký
        bad_reg_csv = "mssv,ho_ten\nSV0001,Nguyễn Văn An\n".encode("utf-8")
        res = parse_import_bytes(bad_reg_csv, "dang_ky.csv").result
        self.assertFalse(res.can_use)
        self.assertTrue(any(e.column == "ma_mon" and e.file == "registration" for e in res.errors))

        # Thiếu cột suc_chua trong CSV phòng
        ok_reg_csv = "mssv,ma_mon\nSV0001,CTDL\n".encode("utf-8")
        bad_room_csv = "ma_phong,toa_nha\nA1-101,A1\n".encode("utf-8")
        res_room = parse_import_bytes(
            ok_reg_csv, "dang_ky.csv", rooms_bytes=bad_room_csv, rooms_filename="phong.csv"
        ).result
        self.assertFalse(res_room.can_use)
        self.assertTrue(any(e.column == "suc_chua" and e.file == "rooms" for e in res_room.errors))

        # File .xlsx thiếu sheet phong
        missing_sheet_xlsx = _make_xlsx_bytes(
            {"dang_ky": [["mssv", "ma_mon"], ["SV0001", "CTDL"]]}
        )
        res_sheet = parse_import_bytes(missing_sheet_xlsx, "thieu_phong.xlsx").result
        self.assertFalse(res_sheet.can_use)
        self.assertTrue(any("phong" in e.message and e.file == "rooms" for e in res_sheet.errors))

    def test_missing_mssv_or_subject_reports_exact_row_number(self):
        reg_csv = (
            "mssv,ho_ten,ma_mon,ten_mon\n"
            "SV0001,An,CTDL,Cấu trúc dữ liệu\n"
            ",Bình,CTDL,Cấu trúc dữ liệu\n"
            "SV0003,Châu,,Lý thuyết đồ thị\n"
        ).encode("utf-8")
        res = parse_import_bytes(reg_csv, "dang_ky.csv").result
        self.assertFalse(res.can_use)
        self.assertEqual(len(res.errors), 2)
        self.assertEqual((res.errors[0].row, res.errors[0].column), (3, "mssv"))
        self.assertEqual((res.errors[1].row, res.errors[1].column), (4, "ma_mon"))
        self.assertEqual(res.preview[1].result, "missing_mssv")

    # ------------------------------------------------------------------
    # 3. Trường hợp dòng trùng (mssv, ma_mon) và trùng mã phòng
    # ------------------------------------------------------------------
    def test_duplicate_enrollments_are_skipped_with_warning(self):
        xlsx = _make_xlsx_bytes(
            {
                "dang_ky": [
                    ["mssv", "ho_ten", "ma_mon", "ten_mon"],
                    ["SV0001", "Nguyễn Văn An", "CTDL", "Cấu trúc dữ liệu"],
                    ["SV0001", "Nguyễn Văn An", "ctdl", "Cấu trúc dữ liệu"],  # trùng sau chuẩn hóa
                    ["SV0001", "Nguyễn Văn An", " CT DL ", "Cấu trúc dữ liệu"],  # trùng lần 2
                    ["SV0002", "Trần Thị Bình", "LTDT", "Lý thuyết đồ thị"],
                ],
                "phong": [
                    ["ma_phong", "suc_chua", "toa_nha"],
                    ["A2-201", 60, "A2"],
                    ["A2-201", 80, "A2"],  # trùng mã phòng
                ],
            }
        )
        parsed = parse_import_bytes(xlsx, "trung.xlsx")
        res = parsed.result

        self.assertTrue(res.can_use)
        self.assertEqual(res.errors, [])
        self.assertEqual(res.summary.enrollments, 2)
        self.assertEqual(res.summary.rooms, 1)
        self.assertEqual(res.preview[1].result, "duplicate")
        self.assertEqual(res.preview[2].result, "duplicate")
        self.assertTrue(
            any("Đã bỏ 2 dòng trùng (mssv, ma_mon)" in w.message for w in res.warnings)
        )
        self.assertTrue(any("1 dòng trùng mã phòng" in w.message for w in res.warnings))

    # ------------------------------------------------------------------
    # 4. Trường hợp sức chứa sai
    # ------------------------------------------------------------------
    def test_invalid_room_capacity_reports_exact_rows(self):
        xlsx = _make_xlsx_bytes(
            {
                "dang_ky": [
                    ["mssv", "ho_ten", "ma_mon", "ten_mon"],
                    ["SV0001", "An", "CTDL", "Cấu trúc dữ liệu"],
                ],
                "phong": [
                    ["ma_phong", "suc_chua", "toa_nha"],
                    ["A1-101", 60, "A1"],       # dòng 2: hợp lệ
                    ["A1-102", 0, "A1"],        # dòng 3: bằng 0
                    ["A1-103", -10, "A1"],      # dòng 4: số âm
                    ["A1-104", "sáu mươi", "A1"],  # dòng 5: chữ
                    ["A1-105", 45.5, "A1"],     # dòng 6: số thập phân
                    ["A1-106", None, "A1"],     # dòng 7: trống
                    ["A1-107", True, "A1"],     # dòng 8: boolean
                ],
            }
        )
        res = parse_import_bytes(xlsx, "sai_suc_chua.xlsx").result
        self.assertFalse(res.can_use)
        self.assertEqual(res.summary.rooms, 1)
        self.assertEqual(len(res.errors), 6)
        self.assertEqual([e.row for e in res.errors], [3, 4, 5, 6, 7, 8])
        for err in res.errors:
            self.assertEqual(err.file, "rooms")
            self.assertEqual(err.column, "suc_chua")
            self.assertIn("số nguyên dương", err.message)

    # ------------------------------------------------------------------
    # 5. Trường hợp ô bắt đầu bằng =, +, -, @ (chống chèn công thức)
    # ------------------------------------------------------------------
    def test_formula_injection_is_blocked_in_xlsx_and_csv(self):
        # Trong .xlsx, openpyxl mở với data_only=False để bắt nguyên công thức "=SUM(1,2)"
        xlsx = _make_xlsx_bytes(
            {
                "dang_ky": [
                    ["mssv", "ho_ten", "ma_mon", "ten_mon"],
                    ["SV0001", "=CMD|' /C calc'!A0", "CTDL", "Cấu trúc dữ liệu"],
                    ["SV0002", "+1+1", "LTDT", "Lý thuyết đồ thị"],
                    ["SV0003", "Trần Bình", "CSDL", "-2+3"],
                    ["SV0004", "@SUM(A1:A2)", "MMT", "Mạng máy tính"],
                    ["SV0005", "Lê Quân", "TOAN-1", "Toán - Tin đại cương"],  # dấu '-' ở giữa: hợp lệ
                ],
                "phong": [
                    ["ma_phong", "suc_chua", "toa_nha"],
                    ["A2-201", 60, "A2"],        # dấu '-' ở giữa: hợp lệ
                    ["=A1", 50, "A2"],           # dòng 3: công thức ở ma_phong
                    ["B1-101", "=30+30", "B1"],  # dòng 4: công thức ở suc_chua
                ],
            }
        )
        parsed = parse_import_bytes(xlsx, "cong_thuc.xlsx")
        res = parsed.result

        self.assertFalse(res.can_use)
        # Chỉ giữ dòng hợp lệ SV0005 và phòng A2-201
        self.assertEqual(res.summary.enrollments, 1)
        self.assertEqual(res.summary.rooms, 1)

        reg_errors = [e for e in res.errors if e.file == "registration"]
        room_errors = [e for e in res.errors if e.file == "rooms"]
        self.assertEqual([(e.row, e.column) for e in reg_errors], [
            (2, "ho_ten"),
            (3, "ho_ten"),
            (4, "ten_mon"),
            (5, "ho_ten"),
        ])
        self.assertEqual([(e.row, e.column) for e in room_errors], [
            (3, "ma_phong"),
            (4, "suc_chua"),
        ])
        self.assertEqual(
            [p.result for p in res.preview],
            ["formula_blocked", "formula_blocked", "formula_blocked", "formula_blocked", "valid"],
        )

        # Kiểm tra helper chống công thức khi xuất file
        self.assertTrue(is_formula_cell("=1+1"))
        self.assertTrue(is_formula_cell("\tABC"))
        self.assertTrue(is_formula_cell(" \t=CMD|calc"))
        self.assertTrue(is_formula_cell("   \n+1+1"))
        self.assertFalse(is_formula_cell("   CTDL  "))
        self.assertFalse(is_formula_cell("A2-201"))
        self.assertEqual(sanitize_excel_text("=SUM(A1:A2)"), "'=SUM(A1:A2)")
        self.assertEqual(sanitize_excel_text(" \t=CMD|calc"), "' \t=CMD|calc")
        self.assertEqual(sanitize_excel_text("Toán - Tin"), "Toán - Tin")

    def test_formula_bypass_with_space_before_control_char_is_blocked(self):
        """[P1] Ô có dấu cách trước \\t/\\n/\\r rồi tới =/+/-/@ không được lọt qua bộ lọc."""
        csv_data = (
            "mssv,ho_ten,ma_mon,ten_mon\n"
            'SV0001," \t=CMD|calc",CTDL,Cấu trúc dữ liệu\n'
            'SV0002,"  \n+1+1",LTDT,Lý thuyết đồ thị\n'
            'SV0003," \r@SUM(1,2)",CSDL,Cơ sở dữ liệu\n'
        ).encode("utf-8")
        parsed = parse_import_bytes(csv_data, "bypass.csv")
        res = parsed.result

        self.assertFalse(res.can_use)
        self.assertEqual(parsed.students, [])
        self.assertEqual(parsed.enrollments, [])
        self.assertEqual([e.row for e in res.errors], [2, 3, 4])
        self.assertEqual([p.result for p in res.preview], ["formula_blocked"] * 3)

    def test_csv_field_limit_and_nul_byte_return_error_instead_of_crash(self):
        """[P1] Ô CSV vượt giới hạn 128 KB hoặc chứa ký tự NUL phải trả ImportResult(can_use=False)."""
        huge_name = "A" * 140_000  # < 5 MB tổng nhưng > 131.072 byte/ô của csv.reader
        huge_csv = f"mssv,ho_ten,ma_mon,ten_mon\nSV0001,{huge_name},CTDL,CTDL\n".encode("utf-8")
        res_huge = parse_import_bytes(huge_csv, "o_qua_dai.csv").result
        self.assertFalse(res_huge.can_use)
        self.assertEqual(len(res_huge.errors), 1)
        self.assertEqual(res_huge.errors[0].file, "registration")

        nul_csv = b"mssv,ma_mon\nSV0001,CT\x00DL\n"
        res_nul = parse_import_bytes(nul_csv, "nul.csv").result
        self.assertFalse(res_nul.can_use)
        self.assertEqual(len(res_nul.errors), 1)

    def test_default_dataset_id_has_random_hex_suffix_avoiding_same_second_collision(self):
        """[P2] Hai lần upload liên tiếp trong cùng một giây sinh dataset_id khác nhau."""
        reg_csv = b"mssv,ma_mon\nSV0001,CTDL\n"
        p1 = parse_import_bytes(reg_csv, "a.csv")
        p2 = parse_import_bytes(reg_csv, "b.csv")
        pattern = r"^upload-\d{8}-\d{6}-[0-9a-f]{6}$"
        self.assertRegex(p1.result.dataset_id, pattern)
        self.assertRegex(p2.result.dataset_id, pattern)
        self.assertNotEqual(p1.result.dataset_id, p2.result.dataset_id)

    def test_empty_rooms_sheet_or_rooms_file_is_rejected(self):
        """[P2] Có gửi sheet/file phòng nhưng không có dòng phòng nào phải báo can_use=False."""
        xlsx_empty_rooms = _make_xlsx_bytes(
            {
                "dang_ky": [["mssv", "ma_mon"], ["SV0001", "CTDL"]],
                "phong": [["ma_phong", "suc_chua", "toa_nha"]],
            }
        )
        res_xlsx = parse_import_bytes(xlsx_empty_rooms, "phong_rong.xlsx").result
        self.assertFalse(res_xlsx.can_use)
        self.assertTrue(
            any(
                e.file == "rooms" and "Không tìm thấy dòng phòng thi hợp lệ" in e.message
                for e in res_xlsx.errors
            )
        )

        reg_csv = b"mssv,ma_mon\nSV0001,CTDL\n"
        empty_rooms_csv = b"ma_phong,suc_chua,toa_nha\n"
        res_csv = parse_import_bytes(
            reg_csv,
            "dang_ky.csv",
            rooms_bytes=empty_rooms_csv,
            rooms_filename="phong.csv",
        ).result
        self.assertFalse(res_csv.can_use)
        self.assertTrue(
            any(
                e.file == "rooms" and "Không tìm thấy dòng phòng thi hợp lệ" in e.message
                for e in res_csv.errors
            )
        )

    def test_case_insensitive_sheet_names_and_duplicate_column_headers(self):
        """[P3] Khớp tên sheet không phân biệt hoa thường và chặn cột tiêu đề bị trùng tên."""
        mixed_case_xlsx = _make_xlsx_bytes(
            {
                "Dang_Ky": [["mssv", "ma_mon"], ["SV0001", "CTDL"]],
                "PHONG": [["ma_phong", "suc_chua"], ["A1-101", 60]],
            }
        )
        res_ok = parse_import_bytes(mixed_case_xlsx, "hoa_thuong.xlsx").result
        self.assertTrue(res_ok.can_use)
        self.assertEqual(res_ok.summary.enrollments, 1)
        self.assertEqual(res_ok.summary.rooms, 1)

        dup_reg_csv = b"mssv,ma_mon,ma_mon\nSV0001,CTDL,LTDT\n"
        res_dup_reg = parse_import_bytes(dup_reg_csv, "trung_cot.csv").result
        self.assertFalse(res_dup_reg.can_use)
        self.assertTrue(
            any(
                e.file == "registration" and e.row == 1 and e.column == "ma_mon"
                for e in res_dup_reg.errors
            )
        )

        dup_room_csv = b"ma_phong,suc_chua,suc_chua\nA1-101,50,60\n"
        res_dup_room = parse_import_bytes(
            b"mssv,ma_mon\nSV0001,CTDL\n",
            "dang_ky.csv",
            rooms_bytes=dup_room_csv,
            rooms_filename="phong_trung_cot.csv",
        ).result
        self.assertFalse(res_dup_room.can_use)
        self.assertTrue(
            any(
                e.file == "rooms" and e.row == 1 and e.column == "suc_chua"
                for e in res_dup_room.errors
            )
        )

    # ------------------------------------------------------------------
    # 6. Ngoại lệ file (sai định dạng, quá 5 MB, file hỏng, xem trước 20 dòng)
    # ------------------------------------------------------------------
    def test_file_format_size_corrupt_and_preview_limit(self):
        # Sai định dạng
        bad_ext = parse_import_bytes(b"hello", "du_lieu.txt").result
        self.assertFalse(bad_ext.can_use)
        self.assertIn("không được hỗ trợ", bad_ext.errors[0].message)

        # Quá 5 MB
        oversized = parse_import_bytes(b"a" * (MAX_IMPORT_FILE_BYTES + 1), "lon.csv").result
        self.assertFalse(oversized.can_use)
        self.assertIn("5 MB", oversized.errors[0].message)

        # File .xlsx hỏng
        corrupt_xlsx = parse_import_bytes(b"not-a-zip-file", "hong.xlsx").result
        self.assertFalse(corrupt_xlsx.can_use)
        self.assertIn("không hợp lệ", corrupt_xlsx.errors[0].message)

        # File .csv sai mã hóa UTF-8
        bad_utf8 = parse_import_bytes(b"\xff\xfe\x00\x00", "sai_ma_hoa.csv").result
        self.assertFalse(bad_utf8.can_use)
        self.assertIn("UTF-8", bad_utf8.errors[0].message)

        # Giới hạn mặc định bảng xem trước đúng 20 dòng đầu
        lines = ["mssv,ma_mon"] + [f"SV{i:04d},CTDL" for i in range(1, 36)]
        many_res = parse_import_bytes("\n".join(lines).encode("utf-8"), "nhieu.csv").result
        self.assertTrue(many_res.can_use)
        self.assertEqual(many_res.summary.enrollments, 35)
        self.assertEqual(len(many_res.preview), 20)
        self.assertEqual(many_res.preview[0].row, 2)
        self.assertEqual(many_res.preview[-1].row, 21)

    # ------------------------------------------------------------------
    # 7. Tiêu chí F01 & F10: File mẫu và cả 4 bộ dữ liệu nhập lại không lỗi
    #    + kiểm chứng lưu thẳng vào SQLite dataset_repo.save_dataset
    # ------------------------------------------------------------------
    def test_template_and_all_four_fixed_datasets_import_cleanly(self):
        # File mẫu .xlsx và cặp .csv
        tpl_xlsx = parse_import_files(DATASETS_DIR / "templates" / "mau_nhap_lieu.xlsx")
        tpl_csv = parse_import_files(
            DATASETS_DIR / "templates" / "dang_ky_mau.csv",
            DATASETS_DIR / "templates" / "phong_mau.csv",
        )
        for parsed in (tpl_xlsx, tpl_csv):
            self.assertTrue(parsed.result.can_use)
            self.assertEqual(parsed.result.errors, [])
            self.assertEqual(parsed.result.warnings, [])
        self.assertEqual(tpl_xlsx.subjects, tpl_csv.subjects)
        self.assertEqual(tpl_xlsx.enrollments, tpl_csv.enrollments)
        self.assertEqual(tpl_xlsx.rooms, tpl_csv.rooms)

        # 4 bộ dữ liệu cố định
        for ds_id in ("small", "medium", "large", "counterexample"):
            folder = DATASETS_DIR / ds_id
            from_xlsx = parse_import_files(folder / "dataset.xlsx", dataset_id=ds_id)
            from_csv = parse_import_files(
                folder / "dang_ky.csv",
                folder / "phong.csv",
                dataset_id=ds_id,
            )
            self.assertTrue(from_xlsx.result.can_use, ds_id)
            self.assertEqual(from_xlsx.result.errors, [], ds_id)
            self.assertEqual(from_xlsx.result.warnings, [], ds_id)
            self.assertTrue(from_csv.result.can_use, ds_id)
            self.assertEqual(from_csv.result.errors, [], ds_id)
            self.assertEqual(from_xlsx.subjects, from_csv.subjects, ds_id)
            self.assertEqual(from_xlsx.students, from_csv.students, ds_id)
            self.assertEqual(from_xlsx.enrollments, from_csv.enrollments, ds_id)
            self.assertEqual(from_xlsx.rooms, from_csv.rooms, ds_id)

            if ds_id == "counterexample":
                self.assertEqual(
                    [sid for sid, _ in from_xlsx.subjects],
                    ["A1", "B1", "A2", "B2", "A3", "B3", "A4", "B4"],
                )

    def test_parsed_import_saves_directly_into_sqlite_and_colors_correctly(self):
        parsed = parse_import_files(
            DATASETS_DIR / "counterexample" / "dataset.xlsx",
            dataset_id="upload-crown-test",
        )
        self.assertTrue(parsed.result.can_use)

        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        try:
            init_schema(conn)
            dataset_repo.save_dataset(
                conn,
                dataset_id=parsed.result.dataset_id,
                name="Upload Crown Test",
                source="upload",
                subjects=parsed.subjects,
                students=parsed.students,
                enrollments=parsed.enrollments,
                rooms=parsed.rooms,
            )
            loaded_subjects = dataset_repo.load_subjects(conn, "upload-crown-test")
            loaded_enrollments = dataset_repo.load_enrollments(conn, "upload-crown-test")
            graph = build_graph(loaded_subjects, loaded_enrollments)
            self.assertEqual(welsh_powell(graph, record_steps=False).colors_used, 4)
            self.assertEqual(dsatur(graph, record_steps=False).colors_used, 2)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
