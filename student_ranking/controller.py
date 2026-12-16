"""Application Controller validates requests and coordinates modules."""
from .dsa_core import DSACore
from .manager import StudentManager
from .storage import StudentStorage


class ApplicationController:
    def __init__(self, storage=None):
        self.storage = storage or StudentStorage()
        self.manager = StudentManager(self.storage.load())
        self.dsa = DSACore(self.manager)

    def _save(self):
        self.storage.save(self.manager.students)

    def add_student(self, student_id, full_name, score):
        student = self.manager.add(student_id, full_name, score)
        self._save()
        return student

    def update_student(self, student_id, full_name=None, score=None):
        student = self.manager.update(student_id, full_name, score)
        self._save()
        return student

    def delete_student(self, student_id):
        student = self.manager.delete(student_id)
        self._save()
        return student

    def search_student(self, student_id):
        if not student_id.strip():
            raise ValueError("Student ID is required.")
        return self.dsa.search_by_id(student_id)

    def ranking(self):
        return self.dsa.full_ranking()

    def top_k(self, k):
        return self.dsa.top_k(k)
