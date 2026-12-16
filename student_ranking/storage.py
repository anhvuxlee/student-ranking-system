"""Safe JSON persistence for student records."""
import json
from pathlib import Path
from .models import Student


class StudentStorage:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path(__file__).resolve().parent.parent / "data" / "students.json"

    def load(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save([])
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("The data file must contain a JSON list.")
            students = [Student.from_dict(item) for item in raw]
            ids = [student.student_id for student in students]
            if len(ids) != len(set(ids)):
                raise ValueError("Duplicate Student IDs found in the data file.")
            return students
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            raise ValueError(
                f"Could not read student data in {self.path}. "
                "The file is invalid; it was not overwritten."
            ) from error

    def save(self, students):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [student.to_dict() for student in students]
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.path)
