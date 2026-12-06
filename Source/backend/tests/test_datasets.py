"""Kiểm thử 4 bộ dữ liệu cố định và file mẫu (F10, F01, F05)."""

from __future__ import annotations

import csv
import tempfile
import unittest
import zipfile
from pathlib import Path

from openpyxl import load_workbook

from algo_fixtures import count_conflicts
from app.algorithms.dsatur import dsatur
from app.algorithms.graph_builder import Graph, build_graph
from app.algorithms.room_allocation import allocate_rooms
from app.algorithms.welsh_powell import welsh_powell
from scripts.generate_datasets import DATASETS_DIR, generate_all

MAX_FILE_BYTES = 5 * 1024 * 1024  # Giới hạn 5 MB theo F01


def _load_xlsx_dataset(
    xlsx_path: Path,
) -> tuple[list[tuple[str, str, str, str]], list[tuple[str, int, str]]]:
    wb = load_workbook(xlsx_path, read_only=True, data_only=True)
    try:
        if wb.sheetnames != ["dang_ky", "phong"]:
            raise AssertionError(f"Sai tên sheet trong {xlsx_path}: {wb.sheetnames}")

        reg_iter = wb["dang_ky"].iter_rows(values_only=True)
        reg_header = list(next(reg_iter))
        if reg_header != ["mssv", "ho_ten", "ma_mon", "ten_mon"]:
            raise AssertionError(f"Sai cột sheet dang_ky: {reg_header}")
        registrations = [
            (str(r[0]), str(r[1]), str(r[2]), str(r[3])) for r in reg_iter
        ]

        room_iter = wb["phong"].iter_rows(values_only=True)
        room_header = list(next(room_iter))
        if room_header != ["ma_phong", "suc_chua", "toa_nha"]:
            raise AssertionError(f"Sai cột sheet phong: {room_header}")
        rooms = [(str(r[0]), int(r[1]), str(r[2])) for r in room_iter]
        return registrations, rooms
    finally:
        wb.close()


def _build_from_registrations(
    registrations: list[tuple[str, str, str, str]],
) -> tuple[Graph, dict[str, list[str]]]:
    subjects_map: dict[str, str] = {}
    enrollments: list[tuple[str, str]] = []
    students_of: dict[str, set[str]] = {}
    for mssv, _, ma_mon, ten_mon in registrations:
        subjects_map.setdefault(ma_mon, ten_mon)
        enrollments.append((mssv, ma_mon))
        students_of.setdefault(ma_mon, set()).add(mssv)
    graph = build_graph(list(subjects_map.items()), enrollments)
    return graph, {k: sorted(v) for k, v in students_of.items()}


class DatasetTests(unittest.TestCase):
    def test_regeneration_is_byte_identical_to_committed_files(self):
        """Tiêu chí F10: chạy lại script với seed cố định ra đúng hệt các file đã commit."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            generate_all(tmp_root)

            expected_rel_paths = [
                Path("templates/mau_nhap_lieu.xlsx"),
                Path("templates/dang_ky_mau.csv"),
                Path("templates/phong_mau.csv"),
            ]
            for ds_id in ("small", "medium", "large", "counterexample"):
                expected_rel_paths.append(Path(ds_id) / "dataset.xlsx")
                expected_rel_paths.append(Path(ds_id) / "dang_ky.csv")
                expected_rel_paths.append(Path(ds_id) / "phong.csv")

            for rel in expected_rel_paths:
                committed = DATASETS_DIR / rel
                regenerated = tmp_root / rel
                self.assertTrue(committed.exists(), f"Thiếu file: {committed}")
                self.assertLessEqual(committed.stat().st_size, MAX_FILE_BYTES)
                if rel.suffix == ".csv":
                    self.assertEqual(
                        committed.read_text(encoding="utf-8"),
                        regenerated.read_text(encoding="utf-8"),
                        f"Nội dung CSV lệch khi chạy lại script: {rel}",
                    )
                else:
                    # So sánh danh sách entry và nội dung XML đã giải nén thay vì raw bytes nén
                    # để tránh lệch vài byte do khác phiên bản zlib giữa Python 3.11/3.12 và 3.14.
                    with (
                        zipfile.ZipFile(committed, "r") as z1,
                        zipfile.ZipFile(regenerated, "r") as z2,
                    ):
                        self.assertEqual(
                            z1.namelist(),
                            z2.namelist(),
                            f"Cấu trúc XLSX lệch khi chạy lại script: {rel}",
                        )
                        for member in z1.namelist():
                            self.assertEqual(
                                z1.read(member),
                                z2.read(member),
                                f"Nội dung {member} trong {rel} bị lệch khi chạy lại script",
                            )

    def test_xlsx_and_csv_match_across_templates_and_samples(self):
        folders = [
            (
                DATASETS_DIR / "templates",
                "mau_nhap_lieu.xlsx",
                "dang_ky_mau.csv",
                "phong_mau.csv",
            ),
            *(
                (DATASETS_DIR / ds_id, "dataset.xlsx", "dang_ky.csv", "phong.csv")
                for ds_id in ("small", "medium", "large", "counterexample")
            ),
        ]
        for folder, xlsx_name, reg_csv_name, room_csv_name in folders:
            xlsx_regs, xlsx_rooms = _load_xlsx_dataset(folder / xlsx_name)
            with (folder / reg_csv_name).open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))
                self.assertEqual(rows[0], ["mssv", "ho_ten", "ma_mon", "ten_mon"])
                csv_regs = [(r[0], r[1], r[2], r[3]) for r in rows[1:]]
            with (folder / room_csv_name).open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))
                self.assertEqual(rows[0], ["ma_phong", "suc_chua", "toa_nha"])
                csv_rooms = [(r[0], int(r[1]), r[2]) for r in rows[1:]]

            self.assertEqual(xlsx_regs, csv_regs, folder.name)
            self.assertEqual(xlsx_rooms, csv_rooms, folder.name)

    def test_scale_and_medium_density_match_f10_spec(self):
        expected = {
            "small": (10, 100),
            "medium": (40, 800),
            "large": (150, 3000),
            "counterexample": (8, 80),
        }
        for ds_id, (exp_subjects, exp_students) in expected.items():
            regs, _ = _load_xlsx_dataset(DATASETS_DIR / ds_id / "dataset.xlsx")
            graph, _ = _build_from_registrations(regs)
            unique_students = {r[0] for r in regs}
            self.assertEqual(len(graph.order), exp_subjects, ds_id)
            self.assertEqual(len(unique_students), exp_students, ds_id)
            if ds_id == "medium":
                density = graph.density()
                self.assertGreaterEqual(density, 0.25)
                self.assertLessEqual(density, 0.35)

    def test_counterexample_crown_trap_behavior(self):
        regs, _ = _load_xlsx_dataset(DATASETS_DIR / "counterexample" / "dataset.xlsx")
        graph, _ = _build_from_registrations(regs)
        self.assertEqual(
            graph.order,
            ["A1", "B1", "A2", "B2", "A3", "B3", "A4", "B4"],
        )
        self.assertEqual(len(graph.edge_list()), 12)
        for v in graph.order:
            self.assertEqual(graph.degree(v), 3)

        wp_res = welsh_powell(graph)
        ds_res = dsatur(graph)
        self.assertEqual(wp_res.colors_used, 4)
        self.assertEqual(ds_res.colors_used, 2)

    def test_zero_conflict_completeness_and_room_capacity_on_all_datasets(self):
        for ds_id in ("small", "medium", "large", "counterexample"):
            regs, rooms = _load_xlsx_dataset(DATASETS_DIR / ds_id / "dataset.xlsx")
            graph, students_of = _build_from_registrations(regs)
            room_cap = {r_id: cap for r_id, cap, _ in rooms}
            active_rooms = [(r_id, cap) for r_id, cap, _ in rooms]

            for algo_fn in (welsh_powell, dsatur):
                res = algo_fn(graph, record_steps=False)
                # Completeness & Zero-Conflict
                self.assertEqual(set(res.color), set(graph.order), ds_id)
                self.assertEqual(count_conflicts(graph, res.color), 0, ds_id)

                # Room Capacity & 1 sinh viên 1 phòng
                slots = allocate_rooms(active_rooms, res.color, students_of, graph.order)
                seated_by_subject: dict[str, list[str]] = {v: [] for v in graph.order}
                for slot in slots:
                    self.assertEqual(slot.shortage, 0, f"{ds_id} - {res.algorithm}")
                    used_rooms_in_slot: set[str] = set()
                    for alloc in slot.allocations:
                        self.assertIsNotNone(alloc.room_id)
                        assert alloc.room_id is not None
                        self.assertNotIn(alloc.room_id, used_rooms_in_slot)
                        used_rooms_in_slot.add(alloc.room_id)
                        self.assertLessEqual(alloc.student_count, room_cap[alloc.room_id])
                        seated_by_subject[alloc.subject_id].extend(alloc.student_ids)

                for subject_id, expected_students in students_of.items():
                    actual = seated_by_subject[subject_id]
                    self.assertEqual(len(actual), len(expected_students), subject_id)
                    self.assertEqual(sorted(actual), expected_students, subject_id)


if __name__ == "__main__":
    unittest.main()
