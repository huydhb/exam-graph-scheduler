"""Kiểm tra DDL SQLite (app/models/schema.sql) áp dụng được và các ràng buộc chính hoạt động."""

import sqlite3
import unittest
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "app" / "models" / "schema.sql"
EXPECTED_TABLES = {
    "datasets", "subjects", "students", "enrollments", "rooms", "exam_configs",
    "fixed_assignments", "algorithm_runs", "run_assignments", "room_allocations",
    "student_seats", "app_state",
}


def new_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    return conn


class SchemaDdlTests(unittest.TestCase):
    def setUp(self):
        self.db = new_db()
        self.db.execute("INSERT INTO datasets VALUES ('d1','Nhỏ','sample',NULL,'2026-12-01T00:00:00')")
        self.db.executemany("INSERT INTO subjects VALUES ('d1',?,?,?)",
                            [("A", "Môn A", 1), ("B", "Môn B", 2)])
        self.db.execute("INSERT INTO students VALUES ('d1','SV1','An')")
        self.db.execute("INSERT INTO rooms VALUES ('d1','R1',60,'A2',1)")

    def tearDown(self):
        self.db.close()

    def test_all_12_tables_exist(self):
        rows = self.db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        self.assertTrue(EXPECTED_TABLES <= {r[0] for r in rows})

    def test_enrollment_cannot_duplicate(self):
        self.db.execute("INSERT INTO enrollments VALUES ('d1','SV1','A')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO enrollments VALUES ('d1','SV1','A')")

    def test_enrollment_requires_existing_subject(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO enrollments VALUES ('d1','SV1','ZZZ')")

    def test_subject_id_must_be_uppercase(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO subjects VALUES ('d1','abc','x',3)")

    def test_room_capacity_positive(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO rooms VALUES ('d1','R2',0,NULL,1)")

    def test_algorithm_must_be_known(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO algorithm_runs (run_id,dataset_id,algorithm,colors_used,created_at)"
                            " VALUES ('r','d1','greedy',2,'t')")

    def test_one_room_one_subject_per_slot(self):
        self.db.execute("INSERT INTO algorithm_runs (run_id,dataset_id,algorithm,colors_used,created_at)"
                        " VALUES ('r','d1','dsatur',2,'t')")
        sql = "INSERT INTO room_allocations (run_id,dataset_id,subject_id,color_id,room_id,student_count)" \
              " VALUES ('r','d1',?,0,'R1',10)"
        self.db.execute(sql, ("A",))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql, ("B",))

    def test_room_allocation_allows_null_room_for_shortage(self):
        self.db.execute("INSERT INTO algorithm_runs (run_id,dataset_id,algorithm,colors_used,created_at)"
                        " VALUES ('r','d1','dsatur',2,'t')")
        sql = "INSERT INTO room_allocations (run_id,dataset_id,subject_id,color_id,room_id,student_count)" \
              " VALUES ('r','d1',?,0,?,5)"
        self.db.execute(sql, ("A", None))
        self.db.execute(sql, ("B", None))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql, ("A", "NO_SUCH_ROOM"))

    def test_app_state_single_row(self):
        self.db.execute("INSERT INTO app_state (id) VALUES (1)")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO app_state (id) VALUES (2)")

    def test_deleting_dataset_cascades(self):
        self.db.execute("INSERT INTO enrollments VALUES ('d1','SV1','A')")
        self.db.execute("DELETE FROM datasets WHERE dataset_id='d1'")
        for table in ("subjects", "students", "enrollments", "rooms"):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
