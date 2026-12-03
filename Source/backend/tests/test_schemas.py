"""Kiểm tra schema Pydantic khớp các JSON mẫu trong Document/ThietKe/chuc_nang/F01–F15."""

import unittest

from pydantic import ValidationError

from app.schemas import (
    AlgorithmRun, AssignmentRequest, Benchmark, ExamConfig, FeasibilityResult,
    GraphResponse, Hint, ImportResult, LowerBound, MoveResponse, RandomOrders,
    Schedule, StudentSchedule, ValidationResult,
)


class SchemaContractTests(unittest.TestCase):
    def test_import_result_f01(self):
        r = ImportResult.model_validate({
            "dataset_id": "upload-20261201-01",
            "summary": {"students": 312, "subjects": 10, "enrollments": 1240, "rooms": 8},
            "preview": [{"row": 2, "mssv": "SV0001", "ma_mon": "CTDL", "ten_mon": "Cấu trúc dữ liệu"}],
            "errors": [{"row": 15, "column": "suc_chua", "message": "Sức chứa phải là số nguyên dương"}],
            "warnings": [{"message": "Đã bỏ 3 dòng trùng (mssv, ma_mon)"}],
            "can_use": False,
        })
        self.assertFalse(r.can_use)

    def test_graph_f02(self):
        g = GraphResponse.model_validate({
            "nodes": [{"id": "CTDL", "name": "Cấu trúc dữ liệu", "student_count": 98,
                       "degree": 5, "color_id": None, "room_ids": []}],
            "edges": [{"source": "CTDL", "target": "LTDT", "weight": 17}],
            "metrics": {"vertices": 10, "edges": 18, "density": 0.4, "max_degree": 5, "isolated": []},
            "components": [["CTDL", "LTDT"]],
        })
        self.assertIsNone(g.nodes[0].color_id)

    def test_run_f04_dsatur_with_steps(self):
        run = AlgorithmRun.model_validate({
            "run_id": "run-07", "algorithm": "dsatur",
            "nodes": [{"id": "C", "name": "...", "student_count": 3, "degree": 3,
                       "color_id": 0, "room_ids": []}],
            "edges": [{"source": "A", "target": "C", "weight": 1}],
            "steps": [{"step": 3, "algorithm": "dsatur", "active_node": "B", "is_fixed": False,
                       "dsat_value": 2, "dsat_snapshot": {"B": 2, "D": 1}, "assigned_color": 2,
                       "explanation": "B có d_sat = 2 lớn nhất."}],
            "metrics": {"colors_used": 3, "execution_time_ms": 0.21,
                        "total_conflicts": 0, "is_valid": True},
        })
        self.assertEqual(run.steps[0].dsat_snapshot["B"], 2)
        self.assertEqual(run.metrics.colors_used, 3)

    def test_welsh_powell_step_has_no_dsat_value(self):
        run = AlgorithmRun.model_validate({
            "run_id": "r", "algorithm": "welsh_powell", "nodes": [], "edges": [],
            "steps": [{"step": 1, "algorithm": "welsh_powell", "active_node": "A",
                       "assigned_color": 0, "explanation": "x"}],
            "metrics": {"colors_used": 1, "execution_time_ms": 0.0,
                        "total_conflicts": 0, "is_valid": True},
        })
        self.assertIsNone(run.steps[0].dsat_value)
        self.assertIsNone(run.steps[0].dsat_snapshot)
        self.assertFalse(run.steps[0].is_fixed)

    def test_schedule_f05_allows_null_room_for_shortage(self):
        s = Schedule.model_validate({
            "slots": [{"color_id": 0, "date": "2026-12-14", "start": "07:30", "end": "09:30",
                       "allocations": [{"subject_id": "MATH101", "room_id": "A2-201", "student_count": 60},
                                       {"subject_id": "MATH101", "room_id": None, "student_count": 5}]}],
            "warnings": [{"color_id": 3, "message": "Ca 4 thiếu 25 chỗ ngồi"}],
        })
        self.assertIsNone(s.slots[0].allocations[1].room_id)

    def test_exam_config_f11(self):
        c = ExamConfig.model_validate({
            "start_date": "2026-12-14", "days_off": ["sunday"], "slots_per_day": 3,
            "slot_times": [{"start": "07:30", "end": "09:30"}, {"start": "09:45", "end": "11:45"},
                           {"start": "13:30", "end": "15:30"}],
            "max_slots": 6,
            "rooms": [{"room_id": "A2-201", "capacity": 60, "building": "A2", "active": True}],
            "fixed_assignments": [{"subject_id": "GDTC", "color_id": 0}],
            "max_exams_per_day": 2,
        })
        self.assertEqual(c.max_slots, 6)

    def test_validation_f12(self):
        v = ValidationResult.model_validate({
            "conflicts": [{"a": "CTDL", "b": "LTDT", "student_count": 17}],
            "unassigned": ["VAN"], "heavy_students": 4,
        })
        self.assertEqual(v.conflicts[0].student_count, 17)

    def test_feasibility_three_levels_only(self):
        for level in ("yes", "no", "unknown"):
            FeasibilityResult.model_validate({"result": level, "reason": "x"})
        with self.assertRaises(ValidationError):
            FeasibilityResult.model_validate({"result": "maybe", "reason": "x"})

    def test_hint_f12(self):
        h = Hint.model_validate({
            "type": "assign",
            "actions": [{"subject_id": "CTDL", "from_color": None, "to_color": 3}],
            "explanation": "...",
            "candidates": [{"subject_id": "CTDL", "dsat": 3, "degree": 5}],
        })
        self.assertIsNone(h.actions[0].from_color)
        with self.assertRaises(ValidationError):
            Hint.model_validate({"type": "bogus", "explanation": "x"})

    def test_lower_bound_f13(self):
        lb = LowerBound.model_validate({
            "clique": ["CTDL", "LTDT", "CSDL", "MMT"], "lower_bound": 4, "is_exact": True,
            "welsh_powell_colors": 5, "dsatur_colors": 4,
            "welsh_powell_optimal": False, "dsatur_optimal": True, "explanation": "...",
        })
        self.assertTrue(lb.dsatur_optimal)

    def test_random_orders_f14_histogram_keys_are_strings(self):
        r = RandomOrders.model_validate({
            "n": 100, "seed": 42, "histogram": {"7": 9, "8": 48, "9": 35, "10": 8},
            "best": 7, "worst": 10, "mean": 8.42, "welsh_powell_colors": 8, "dsatur_colors": 7,
        })
        self.assertEqual(sum(r.histogram.values()), 100)

    def test_benchmark_f08(self):
        b = Benchmark.model_validate({
            "dataset": {"id": "counterexample", "vertices": 8, "students": 80, "edges": 12, "density": 0.4286},
            "lower_bound": 2,
            "results": [
                {"algorithm": "welsh_powell", "colors_used": 4, "execution_time_ms": 0.03,
                 "peak_rooms": 2, "total_allocations": 8, "heavy_students": 0, "is_valid": True},
                {"algorithm": "dsatur", "colors_used": 2, "execution_time_ms": 0.05,
                 "peak_rooms": 4, "total_allocations": 8, "heavy_students": 0, "is_valid": True},
            ],
        })
        self.assertEqual([x.colors_used for x in b.results], [4, 2])

    def test_student_schedule_f15(self):
        s = StudentSchedule.model_validate({
            "mssv": "SV0001", "full_name": "Nguyễn Văn An",
            "exams": [{"subject_id": "CTDL", "subject_name": "Cấu trúc dữ liệu", "color_id": 0,
                       "date": "2026-12-14", "start": "07:30", "end": "09:30", "room_id": "A2-201"}],
        })
        self.assertEqual(s.exams[0].room_id, "A2-201")

    def test_move_response_uses_with_key(self):
        m = MoveResponse.model_validate(
            {"ok": False, "conflicts": [{"with": "LTDT", "student_ids": ["SV0001"]}]})
        self.assertEqual(m.conflicts[0].with_, "LTDT")
        self.assertIn("with", m.model_dump(by_alias=True)["conflicts"][0])

    def test_rejects_invalid_values(self):
        with self.assertRaises(ValidationError):  # trọng số cạnh phải >= 1
            GraphResponse.model_validate({
                "nodes": [], "edges": [{"source": "A", "target": "B", "weight": 0}],
                "metrics": {"vertices": 0, "edges": 0, "density": 0.0, "max_degree": 0}})
        with self.assertRaises(ValidationError):  # sức chứa phải > 0
            ExamConfig.model_validate({
                "start_date": "2026-12-14", "slots_per_day": 1,
                "slot_times": [{"start": "07:30", "end": "09:30"}], "max_slots": 1,
                "rooms": [{"room_id": "A", "capacity": 0}], "max_exams_per_day": 1})
        with self.assertRaises(ValidationError):  # color_id trong assignment phải >= 0
            AssignmentRequest.model_validate({"assignment": {"CTDL": -1}})


if __name__ == "__main__":
    unittest.main()
