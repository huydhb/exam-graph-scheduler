"""Kiểm thử script benchmark 4 bộ (Bảng 4.2) và tính toàn vẹn gói Release/ (Tuần 4)."""

from __future__ import annotations

import csv
import tempfile
import unittest
import zipfile
from pathlib import Path

from app.algorithms.graph_builder import build_graph
from app.algorithms.welsh_powell import welsh_powell
from app.io.excel_reader import parse_import_files
from scripts.run_benchmark import (
    DATASETS_DIR,
    _measure_median_ms,
    run_all_benchmarks,
    write_benchmark_reports,
)

REPO_ROOT = DATASETS_DIR.parent.parent
RELEASE_DIR = REPO_ROOT / "Release"


class BenchmarkAndReleaseTests(unittest.TestCase):
    def test_run_all_benchmarks_invariants_and_report_generation(self) -> None:
        rows = run_all_benchmarks(DATASETS_DIR, repeats=3, random_trials=20, random_seed=7)
        self.assertEqual([r.dataset_id for r in rows], ["small", "medium", "large", "counterexample"])

        by_id = {r.dataset_id: r for r in rows}
        for r in rows:
            self.assertEqual(r.welsh_powell.conflicts, 0, r.dataset_id)
            self.assertEqual(r.welsh_powell.unassigned, 0, r.dataset_id)
            self.assertEqual(r.welsh_powell.shortage, 0, r.dataset_id)
            self.assertEqual(r.dsatur.conflicts, 0, r.dataset_id)
            self.assertEqual(r.dsatur.unassigned, 0, r.dataset_id)
            self.assertEqual(r.dsatur.shortage, 0, r.dataset_id)
            self.assertLessEqual(r.lower_bound, r.dsatur.colors_used, r.dataset_id)
            self.assertLessEqual(r.lower_bound, r.welsh_powell.colors_used, r.dataset_id)
            self.assertLessEqual(r.random_best, r.random_mean, r.dataset_id)
            self.assertLessEqual(r.random_mean, r.random_worst, r.dataset_id)

        # Kiểm chứng các kết quả đặc trưng của 4 bộ cố định
        self.assertTrue(0.25 <= by_id["medium"].density <= 0.35)
        self.assertLess(by_id["medium"].dsatur.colors_used, by_id["medium"].welsh_powell.colors_used)
        self.assertEqual(by_id["large"].dsatur.colors_used, by_id["large"].lower_bound)
        self.assertTrue(by_id["large"].dsatur.is_optimal)
        self.assertEqual(by_id["counterexample"].lower_bound, 2)
        self.assertEqual(by_id["counterexample"].welsh_powell.colors_used, 4)
        self.assertEqual(by_id["counterexample"].dsatur.colors_used, 2)
        self.assertTrue(by_id["counterexample"].dsatur.is_optimal)
        self.assertFalse(by_id["counterexample"].welsh_powell.is_optimal)

        with tempfile.TemporaryDirectory() as tmp:
            md_path, csv_path = write_benchmark_reports(rows, Path(tmp))
            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("Bảng 4.2", md_text)
            self.assertIn("số ca thuật toán dùng", md_text)
            self.assertIn("Bộ Bẫy (Crown)", md_text)
            # Báo cáo phải nội suy động random_trials=20 và random_seed=7 thay vì hardcode 100/42
            self.assertIn("20 thứ tự đỉnh ngẫu nhiên (F14)", md_text)
            self.assertIn("Ngẫu nhiên (20 lần, seed=7)", md_text)
            self.assertNotIn("100 thứ tự đỉnh ngẫu nhiên", md_text)

            with csv_path.open("r", encoding="utf-8", newline="") as f:
                csv_rows = list(csv.reader(f))
            self.assertEqual(len(csv_rows), 5)  # 1 dòng tiêu đề + 4 bộ dữ liệu
            self.assertEqual([r[0] for r in csv_rows[1:]], ["small", "medium", "large", "counterexample"])

    def test_measure_median_ms_rejects_non_positive_repeats(self) -> None:
        g = build_graph([("A", "Môn A")], [("SV1", "A")])
        with self.assertRaises(ValueError):
            _measure_median_ms(welsh_powell, g, repeats=0)
        with self.assertRaises(ValueError):
            _measure_median_ms(welsh_powell, g, repeats=-2)

    def test_committed_table_4_2_files_match_deterministic_metrics(self) -> None:
        md_file = DATASETS_DIR / "benchmark_table_4_2.md"
        csv_file = DATASETS_DIR / "benchmark_table_4_2.csv"
        self.assertTrue(md_file.exists(), "Thiếu Source/datasets/benchmark_table_4_2.md")
        self.assertTrue(csv_file.exists(), "Thiếu Source/datasets/benchmark_table_4_2.csv")

        with csv_file.open("r", encoding="utf-8", newline="") as f:
            records = list(csv.DictReader(f))
        self.assertEqual([r["dataset_id"] for r in records], ["small", "medium", "large", "counterexample"])

        by_id = {r["dataset_id"]: r for r in records}
        self.assertEqual((by_id["small"]["wp_colors"], by_id["small"]["dsatur_colors"]), ("4", "4"))
        self.assertEqual((by_id["medium"]["wp_colors"], by_id["medium"]["dsatur_colors"]), ("9", "8"))
        self.assertEqual((by_id["large"]["wp_colors"], by_id["large"]["dsatur_colors"]), ("29", "28"))
        self.assertEqual(
            (by_id["counterexample"]["lower_bound"], by_id["counterexample"]["wp_colors"], by_id["counterexample"]["dsatur_colors"]),
            ("2", "4", "2"),
        )
        for rec in records:
            self.assertEqual(rec["wp_shortage"], "0")
            self.assertEqual(rec["dsatur_shortage"], "0")

    def test_release_package_files_and_sample_data_integrity(self) -> None:
        for rel in ("run_app.bat", "start-dev.ps1", "README.txt", "web-link.txt"):
            self.assertTrue((RELEASE_DIR / rel).exists(), f"Thiếu file Release/{rel}")

        launcher_ps1 = (RELEASE_DIR / "start-dev.ps1").read_text(encoding="utf-8")
        self.assertIn("$env:VITE_USE_MOCK = 'false'", launcher_ps1)
        self.assertIn("taskkill /PID", launcher_ps1)
        self.assertIn("/T /F", launcher_ps1)

        mapping = {
            "mau_nhap_lieu.xlsx": DATASETS_DIR / "templates" / "mau_nhap_lieu.xlsx",
            "bo_nho_small.xlsx": DATASETS_DIR / "small" / "dataset.xlsx",
            "bo_vua_medium.xlsx": DATASETS_DIR / "medium" / "dataset.xlsx",
            "bo_lon_large.xlsx": DATASETS_DIR / "large" / "dataset.xlsx",
            "bo_bay_crown.xlsx": DATASETS_DIR / "counterexample" / "dataset.xlsx",
        }
        sample_dir = RELEASE_DIR / "sample-data"
        for release_name, src_path in mapping.items():
            dst_path = sample_dir / release_name
            self.assertTrue(dst_path.exists(), f"Thiếu Release/sample-data/{release_name}")

            # So sánh từng entry XML đã giải nén giống test_datasets.py
            with zipfile.ZipFile(src_path, "r") as z_src, zipfile.ZipFile(dst_path, "r") as z_dst:
                self.assertEqual(z_src.namelist(), z_dst.namelist(), release_name)
                for member in z_src.namelist():
                    self.assertEqual(z_src.read(member), z_dst.read(member), f"{release_name}:{member}")

            # Xác nhận mọi file mẫu trong Release/ đọc qua F01 không lỗi
            parsed = parse_import_files(dst_path)
            self.assertTrue(parsed.result.can_use, release_name)
            self.assertEqual(parsed.result.errors, [], release_name)


if __name__ == "__main__":
    unittest.main()
