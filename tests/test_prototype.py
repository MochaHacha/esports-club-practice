import sqlite3
import unittest
from pathlib import Path

from club import conflicts, event, result, summary

ROOT = Path(__file__).resolve().parents[1]


class AlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            event("T1", 1, "2026-11-25T18:00", "2026-11-25T19:00"),
            event("M1", 1, "2026-11-25T20:00", "2026-11-25T21:00"),
            event("T2", 2, "2026-11-25T18:00", "2026-11-25T19:00"),
        ]

    def check_conflicts(self, start, end):
        candidate = event("NEW", 1, "2026-11-25T" + start, "2026-11-25T" + end)
        return conflicts(self.items, candidate)

    def test_overlap_with_training(self):
        self.assertEqual(self.check_conflicts("18:30", "19:30"), ["T1"])

    def test_interval_can_touch(self):
        self.assertEqual(self.check_conflicts("19:00", "20:00"), [])

    def test_two_conflicts_sorted(self):
        self.assertEqual(self.check_conflicts("18:30", "20:30"), ["M1", "T1"])

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            event("BAD", 1, "2026-11-25T19:00", "2026-11-25T19:00")

    def test_noncanonical_time(self):
        with self.assertRaises(ValueError):
            event("BAD", 1, "2026-11-25T8:00", "2026-11-25T09:00")

    def test_empty_summary(self):
        self.assertEqual(summary([], 1), (0, 0, 0, 0, 0, 0))

    def test_wins_draws_losses_and_filtering(self):
        rows = [result("M1", 1, 2, 0), result("M2", 1, 1, 1),
                result("M3", 1, 0, 2), result("M4", 2, 3, 0)]
        self.assertEqual(summary(rows, 1), (3, 1, 1, 1, 3, 3))

    def test_negative_score(self):
        with self.assertRaises(ValueError):
            result("M1", 1, -1, 0)


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        for file in ("schema.sql", "demo.sql"):
            self.db.executescript((ROOT / "sql" / file).read_text(encoding="utf-8"))

    def test_foreign_keys(self):
        self.assertEqual(self.db.execute("PRAGMA foreign_keys").fetchone(), (1,))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO event VALUES ('X',999,'TRAINING','2026-11-25T18:00','2026-11-25T19:00')")

    def test_duplicate_registration(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO registration VALUES (1,1,'confirmed')")

    def test_reject_result_for_training(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO match_result VALUES ('T1',2,1)")

    def test_read_back_matches(self):
        rows = self.db.execute("SELECT event_id, team_id, scored, conceded FROM results").fetchall()
        self.assertEqual(summary([result(*row) for row in rows], 1), (3,1,1,1,3,3))

    def test_bad_interval(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO event VALUES ('X',1,'TRAINING','2026-11-25T19:00','2026-11-25T18:00')")


if __name__ == "__main__":
    unittest.main()

