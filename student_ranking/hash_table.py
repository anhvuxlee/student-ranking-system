"""A simple separate-chaining Hash Table for Student ID lookup."""
from dataclasses import dataclass
from typing import Optional
from .models import Student


@dataclass
class _Node:
    key: str
    value: Student
    next: Optional["_Node"] = None


class StudentHashTable:
    """Maps Student IDs to records; average insert/search/delete is O(1)."""

    def __init__(self, capacity=17):
        self._buckets = [None] * capacity
        self._size = 0

    def _index(self, key):
        # Polynomial rolling hash; modulo maps the hash to a bucket.
        value = 0
        for char in key:
            value = (value * 31 + ord(char)) % len(self._buckets)
        return value

    def __len__(self):
        return self._size

    def get(self, student_id):
        node = self._buckets[self._index(student_id)]
        while node:
            if node.key == student_id:
                return node.value
            node = node.next
        return None

    def insert(self, student):
        index = self._index(student.student_id)
        node = self._buckets[index]
        while node:
            if node.key == student.student_id:
                node.value = student
                return
            node = node.next
        self._buckets[index] = _Node(student.student_id, student, self._buckets[index])
        self._size += 1

    def delete(self, student_id):
        index = self._index(student_id)
        current = self._buckets[index]
        previous = None
        while current:
            if current.key == student_id:
                if previous is None:
                    self._buckets[index] = current.next
                else:
                    previous.next = current.next
                self._size -= 1
                return current.value
            previous, current = current, current.next
        return None

    def values(self):
        result = []
        for node in self._buckets:
            while node:
                result.append(node.value)
                node = node.next
        return result
