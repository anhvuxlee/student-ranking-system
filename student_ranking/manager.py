"""Student record CRUD operations and Hash Table index maintenance."""
from .hash_table import StudentHashTable
from .models import Student


class StudentManager:
    def __init__(self, students=()):
        self._students = list(students)
        self._index = StudentHashTable()
        for student in self._students:
            if self._index.get(student.student_id):
                raise ValueError(f"Duplicate Student ID: {student.student_id}")
            self._index.insert(student)

    @property
    def students(self):
        return list(self._students)

    def find(self, student_id):
        return self._index.get(student_id.strip())

    def add(self, student_id, full_name, score):
        student_id = student_id.strip()
        if self.find(student_id):
            raise ValueError("Student ID already exists.")
        student = Student(student_id, full_name.strip(), float(score))
        self._students.append(student)
        self._index.insert(student)
        return student

    def update(self, student_id, full_name=None, score=None):
        student_id = student_id.strip()
        old = self.find(student_id)
        if old is None:
            raise ValueError("Student ID was not found.")
        updated = Student(
            old.student_id,
            old.full_name if full_name is None or not full_name.strip() else full_name.strip(),
            old.score if score is None else float(score),
        )
        self._index.insert(updated)
        self._students = [updated if s.student_id == student_id else s for s in self._students]
        return updated

    def delete(self, student_id):
        student = self._index.delete(student_id.strip())
        if student is None:
            raise ValueError("Student ID was not found.")
        self._students = [s for s in self._students if s.student_id != student_id.strip()]
        return student
