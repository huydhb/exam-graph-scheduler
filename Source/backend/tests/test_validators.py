"""Kiểm thử bộ kiểm chứng dùng chung và quy đổi ngày/giờ thi (validators.py)."""

import unittest

from algo_fixtures import example_graph
from app.algorithms.validators import (
    exam_date_for_slot,
    find_coloring_conflicts,
    find_heavy_students,
    find_unassigned_subjects,
    slot_window,
    validate_slot_times,
)


class ValidatorTests(unittest.TestCase):
    def test_slot_time_validation_detects_overlap_and_reverse(self):
        self.assertIsNone(validate_slot_times([("07:30", "09:30"), ("09:45", "11:45")]))
        self.assertIsNotNone(validate_slot_times([("09:30", "07:30")]))
        overlap = validate_slot_times([("07:30", "09:30"), ("09:00", "11:00")])
        self.assertIn("chồng giờ", overlap or "")

    def test_exam_date_skips_sunday_and_holidays(self):
        # 2026-12-12 là Thứ Bảy; nghỉ Chủ Nhật nên ngày thi kế tiếp (day_index=1) phải là Thứ Hai 2026-12-14.
        self.assertEqual(exam_date_for_slot("2026-12-12", ["sunday"], 3, 0), "2026-12-12")
        self.assertEqual(exam_date_for_slot("2026-12-12", ["sunday"], 3, 2), "2026-12-12")
        self.assertEqual(exam_date_for_slot("2026-12-12", ["sunday"], 3, 3), "2026-12-14")

        day, start, end = slot_window(
            "2026-12-14", ["sunday"], [("07:30", "09:30"), ("13:30", "15:30")], 3
        )
        self.assertEqual((day, start, end), ("2026-12-15", "13:30", "15:30"))

    def test_conflicts_and_unassigned_subjects(self):
        g = example_graph()
        self.assertEqual(find_coloring_conflicts(g, {"A": 0, "B": 0, "C": 1}), [("A", "B", 1)])
        self.assertEqual(find_unassigned_subjects(g, {"A": 0, "C": 1}), ["B", "D"])

    def test_heavy_students_threshold_is_at_least_max_exams_per_day(self):
        enrollments = [("SV1", "A"), ("SV1", "B"), ("SV2", "A"), ("SV2", "C")]
        # 3 ca/ngày: color_id 0 và 2 cùng ngày 2026-12-14; color_id 3 sang ngày 2026-12-15.
        assignment = {"A": 0, "B": 2, "C": 3}
        heavy = find_heavy_students(enrollments, assignment, "2026-12-14", ["sunday"], 3, 2)
        self.assertEqual(heavy, [{"mssv": "SV1", "date": "2026-12-14", "subject_ids": ["A", "B"]}])


if __name__ == "__main__":
    unittest.main()
