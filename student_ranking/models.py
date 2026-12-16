"""Core student model and ranking result structures."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Student:
    student_id: str
    full_name: str
    score: float

    def __post_init__(self):
        if not self.student_id.strip():
            raise ValueError("Student ID is required.")
        if not self.full_name.strip():
            raise ValueError("Student name is required.")
        if isinstance(self.score, bool) or not isinstance(self.score, (int, float)):
            raise ValueError("Score must be numeric.")
        if not 0 <= self.score <= 100:
            raise ValueError("Score must be between 0 and 100.")

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "score": self.score,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            student_id=str(data["student_id"]).strip(),
            full_name=str(data["full_name"]).strip(),
            score=float(data["score"]),
        )


@dataclass(frozen=True)
class RankedStudent:
    student: Student
    rank: int
