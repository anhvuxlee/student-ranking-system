import tempfile
import unittest
from pathlib import Path

from student_ranking.algorithms import MaxHeap, assign_competition_ranks, merge_sort_students
from student_ranking.controller import ApplicationController
from student_ranking.hash_table import StudentHashTable
from student_ranking.models import Student
from student_ranking.storage import StudentStorage


def sample_students():
    return [
        Student("S003", "Charlie Nguyen", 85),
        Student("S001", "An Nguyen", 95),
        Student("S002", "Binh Tran", 95),
        Student("S004", "Duc Le", 72),
        Student("S005", "Ha Pham", 60),
    ]


class HashTableTests(unittest.TestCase):
    def test_insert_lookup_delete_and_collision_handling(self):
        table = StudentHashTable(capacity=2)
        records = sample_students()
        for item in records:
            table.insert(item)
        self.assertEqual(table.get("S001"), records[1])
        self.assertEqual(len(table), 5)
        self.assertEqual(table.delete("S001"), records[1])
        self.assertIsNone(table.get("S001"))
        self.assertEqual(len(table), 4)

    def test_update_existing_key_does_not_increase_size(self):
        table = StudentHashTable()
        first = Student("S1", "First", 50)
        second = Student("S1", "Updated", 80)
        table.insert(first); table.insert(second)
        self.assertEqual(len(table), 1)
        self.assertEqual(table.get("S1"), second)


class AlgorithmTests(unittest.TestCase):
    def test_merge_sort_descending_and_deterministic_ties(self):
        result = merge_sort_students(sample_students())
        self.assertEqual([s.student_id for s in result], ["S001", "S002", "S003", "S004", "S005"])

    def test_competition_ranking_ties_share_rank(self):
        ranked = assign_competition_ranks(merge_sort_students(sample_students()))
        self.assertEqual([item.rank for item in ranked], [1, 1, 3, 4, 5])

    def test_max_heap_top_k_matches_sorted_reference(self):
        students = sample_students()
        expected = merge_sort_students(students)[:3]
        self.assertEqual(MaxHeap(students).top_k(3), expected)
        self.assertEqual(MaxHeap(students).top_k(20), merge_sort_students(students))

    def test_empty_heap_raises(self):
        with self.assertRaises(IndexError):
            MaxHeap().pop_max()


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "students.json"
        self.storage = StudentStorage(self.path)
        self.app = ApplicationController(self.storage)

    def tearDown(self):
        self.temp.cleanup()

    def test_crud_search_and_persistence(self):
        self.app.add_student("S100", "Minh Do", 88)
        self.assertEqual(self.app.search_student("S100").full_name, "Minh Do")
        self.app.update_student("S100", score=91)
        self.assertEqual(self.app.search_student("S100").score, 91)
        reloaded = ApplicationController(self.storage)
        self.assertEqual(reloaded.search_student("S100").score, 91)
        reloaded.delete_student("S100")
        self.assertIsNone(ApplicationController(self.storage).search_student("S100"))

    def test_duplicate_id_rejected(self):
        self.app.add_student("S1", "Student One", 70)
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.app.add_student("S1", "Duplicate", 80)

    def test_invalid_score_and_missing_record_rejected(self):
        with self.assertRaises(ValueError):
            self.app.add_student("S2", "Invalid", 101)
        with self.assertRaises(ValueError):
            self.app.delete_student("UNKNOWN")

    def test_top_k_validation(self):
        with self.assertRaises(ValueError):
            self.app.top_k(-1)

    def test_empty_storage_load(self):
        self.assertEqual(self.storage.load(), [])


if __name__ == "__main__":
    unittest.main()
