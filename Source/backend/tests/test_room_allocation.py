import unittest

from app.algorithms.room_allocation import allocate_rooms, allocate_slot


def students(prefix: str, n: int) -> list[str]:
    return [f"{prefix}{i:03d}" for i in range(n)]


def by_room(slot):
    out = {}
    for a in slot.allocations:
        out.setdefault(a.room_id, []).append(a)
    return out


class AllocateSlotTests(unittest.TestCase):
    def test_smallest_room_that_fits_is_used(self):
        rooms = [("BIG", 100), ("MID", 60), ("SMALL", 40)]
        slot = allocate_slot(0, rooms, [("X", students("x", 35))])
        self.assertEqual([(a.room_id, a.student_count) for a in slot.allocations], [("SMALL", 35)])
        self.assertEqual(slot.warnings, [])

    def test_subjects_are_placed_largest_first(self):
        # Nếu môn nhỏ vào trước sẽ chiếm phòng 60 và môn 55 không còn phòng đủ chỗ.
        rooms = [("R60", 60), ("R30", 30)]
        slot = allocate_slot(0, rooms, [("SMALL", students("s", 20)), ("LARGE", students("l", 55))])
        placed = {a.subject_id: a.room_id for a in slot.allocations}
        self.assertEqual(placed, {"LARGE": "R60", "SMALL": "R30"})

    def test_big_subject_is_split_across_largest_rooms(self):
        rooms = [("A", 40), ("B", 50), ("C", 60)]
        slot = allocate_slot(0, rooms, [("X", students("x", 100))])
        self.assertEqual([(a.room_id, a.student_count) for a in slot.allocations], [("C", 60), ("B", 40)])
        self.assertEqual(slot.warnings, [])

    def test_each_student_has_exactly_one_room_and_all_are_seated(self):
        rooms = [("A", 40), ("B", 50), ("C", 60)]
        pupils = students("x", 100)
        slot = allocate_slot(0, rooms, [("X", pupils)])
        seated = [s for a in slot.allocations for s in a.student_ids]
        self.assertEqual(sorted(seated), sorted(pupils))
        self.assertEqual(len(seated), len(set(seated)))

    def test_students_are_split_in_mssv_order(self):
        rooms = [("A", 2), ("B", 2)]
        slot = allocate_slot(0, rooms, [("X", ["S3", "S1", "S4", "S2"])])
        got = {a.room_id: a.student_ids for a in slot.allocations}
        self.assertEqual(sorted(sum(got.values(), [])), ["S1", "S2", "S3", "S4"])
        first, second = slot.allocations
        self.assertEqual(first.student_ids, ["S1", "S2"])
        self.assertEqual(second.student_ids, ["S3", "S4"])

    def test_no_room_exceeds_capacity(self):
        rooms = [("A", 30), ("B", 45), ("C", 60), ("D", 25)]
        subjects = [("X", students("x", 70)), ("Y", students("y", 40)), ("Z", students("z", 20))]
        slot = allocate_slot(0, rooms, subjects)
        capacity = dict(rooms)
        for a in slot.allocations:
            if a.room_id is not None:
                self.assertLessEqual(a.student_count, capacity[a.room_id])

    def test_one_room_holds_one_subject_per_slot(self):
        rooms = [("A", 100), ("B", 100), ("C", 100)]
        subjects = [("X", students("x", 10)), ("Y", students("y", 10)), ("Z", students("z", 10))]
        slot = allocate_slot(0, rooms, subjects)
        for room_id, allocations in by_room(slot).items():
            self.assertEqual(len({a.subject_id for a in allocations}), 1, room_id)

    def test_subject_count_per_subject_equals_total_students(self):
        rooms = [("A", 40), ("B", 50), ("C", 60)]
        subjects = [("X", students("x", 100)), ("Y", students("y", 30))]
        slot = allocate_slot(0, rooms, subjects)
        for subject_id, pupils in subjects:
            total = sum(a.student_count for a in slot.allocations if a.subject_id == subject_id)
            self.assertEqual(total, len(pupils))

    def test_warns_when_rooms_are_removed(self):
        pupils = students("x", 100)
        slot = allocate_slot(3, [("A", 40), ("B", 35)], [("X", pupils)])  # 75 chỗ cho 100 SV
        self.assertEqual(slot.shortage, 25)
        shortage = [w for w in slot.warnings if w["shortage"] is not None]
        self.assertEqual(len(shortage), 1)
        self.assertEqual(shortage[0]["color_id"], 3)
        self.assertIn("Ca 4 thiếu 25 chỗ ngồi", shortage[0]["message"])
        unseated = [a for a in slot.allocations if a.room_id is None]
        self.assertEqual(sum(a.student_count for a in unseated), 25)

    def test_unseated_students_are_still_accounted_for(self):
        pupils = students("x", 100)
        slot = allocate_slot(0, [("A", 40)], [("X", pupils)])
        everyone = [s for a in slot.allocations for s in a.student_ids]
        self.assertEqual(sorted(everyone), sorted(pupils))

    def test_more_subjects_than_rooms_warns_and_reports_shortage(self):
        subjects = [("X", students("x", 10)), ("Y", students("y", 10))]
        slot = allocate_slot(0, [("A", 100)], subjects)
        self.assertEqual(slot.shortage, 10)
        self.assertTrue(any("chỉ có 1 phòng" in w["message"] for w in slot.warnings))

    def test_total_capacity_precheck_warns(self):
        slot = allocate_slot(0, [("A", 30)], [("X", students("x", 50))])
        self.assertTrue(any("tổng sức chứa chỉ 30" in w["message"] for w in slot.warnings))

    def test_subject_without_students_needs_no_room(self):
        slot = allocate_slot(0, [("A", 30)], [("X", []), ("Y", students("y", 5))])
        self.assertEqual([a.subject_id for a in slot.allocations], ["Y"])
        self.assertEqual(slot.warnings, [])

    def test_empty_slot_and_no_rooms(self):
        self.assertEqual(allocate_slot(0, [("A", 30)], []).allocations, [])
        slot = allocate_slot(0, [], [("X", students("x", 4))])
        self.assertEqual(slot.shortage, 4)

    def test_equal_sizes_keep_input_order(self):
        rooms = [("A", 10), ("B", 10)]
        slot = allocate_slot(0, rooms, [("X", students("x", 10)), ("Y", students("y", 10))])
        self.assertEqual([(a.subject_id, a.room_id) for a in slot.allocations], [("X", "A"), ("Y", "B")])


class AllocateRoomsTests(unittest.TestCase):
    def test_allocates_every_slot_separately(self):
        color = {"X": 0, "Y": 1, "Z": 1}
        members = {"X": students("x", 30), "Y": students("y", 20), "Z": students("z", 10)}
        result = allocate_rooms([("A", 50), ("B", 25)], color, members, ["X", "Y", "Z"])
        self.assertEqual([s.color_id for s in result], [0, 1])
        self.assertEqual({a.subject_id for a in result[0].allocations}, {"X"})
        self.assertEqual({a.subject_id for a in result[1].allocations}, {"Y", "Z"})
        # Cùng một phòng được dùng lại ở ca khác (khác ca nên không xung đột).
        self.assertEqual(result[0].allocations[0].room_id, "A")

    def test_empty_schedule(self):
        self.assertEqual(allocate_rooms([("A", 10)], {}, {}, []), [])


if __name__ == "__main__":
    unittest.main()
