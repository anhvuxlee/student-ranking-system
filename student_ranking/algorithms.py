"""Merge Sort, Max-Heap and competition ranking algorithms."""
from .models import RankedStudent


def _comes_before(left, right):
    """Descending score; ascending ID for deterministic display of ties."""
    if left.score != right.score:
        return left.score > right.score
    return left.student_id.casefold() < right.student_id.casefold()


def merge_sort_students(students):
    """Return a new list ordered by score descending in O(n log n) time."""
    items = list(students)
    if len(items) <= 1:
        return items
    middle = len(items) // 2
    left = merge_sort_students(items[:middle])
    right = merge_sort_students(items[middle:])
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if _comes_before(left[i], right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def assign_competition_ranks(sorted_students):
    """Equal scores share rank (1, 1, 3); ID only controls display order."""
    ranked = []
    previous_score = None
    current_rank = 0
    for position, student in enumerate(sorted_students, start=1):
        if previous_score is None or student.score != previous_score:
            current_rank = position
            previous_score = student.score
        ranked.append(RankedStudent(student, current_rank))
    return ranked


class MaxHeap:
    """Array-backed max heap ordered by score, then Student ID."""
    def __init__(self, students=()):
        self._data = list(students)
        for index in range(len(self._data) // 2 - 1, -1, -1):
            self._sift_down(index)

    @staticmethod
    def _higher(left, right):
        if left.score != right.score:
            return left.score > right.score
        return left.student_id.casefold() < right.student_id.casefold()

    def __len__(self):
        return len(self._data)

    def _sift_down(self, index):
        size = len(self._data)
        while True:
            largest = index
            left, right = 2 * index + 1, 2 * index + 2
            if left < size and self._higher(self._data[left], self._data[largest]):
                largest = left
            if right < size and self._higher(self._data[right], self._data[largest]):
                largest = right
            if largest == index:
                return
            self._data[index], self._data[largest] = self._data[largest], self._data[index]
            index = largest

    def pop_max(self):
        if not self._data:
            raise IndexError("pop from empty heap")
        maximum = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return maximum

    def top_k(self, k):
        if k < 0:
            raise ValueError("K cannot be negative.")
        result = []
        for _ in range(min(k, len(self._data))):
            result.append(self.pop_max())
        return result
