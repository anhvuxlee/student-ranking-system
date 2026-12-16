"""DSA facade: Hash Table lookup, Merge Sort ranking and Max-Heap Top-K."""
from .algorithms import MaxHeap, assign_competition_ranks, merge_sort_students


class DSACore:
    def __init__(self, manager):
        self.manager = manager

    def search_by_id(self, student_id):
        return self.manager.find(student_id)

    def full_ranking(self):
        ordered = merge_sort_students(self.manager.students)
        return assign_competition_ranks(ordered)

    def top_k(self, k):
        if isinstance(k, bool) or int(k) != k or k < 0:
            raise ValueError("K must be a non-negative integer.")
        heap = MaxHeap(self.manager.students)
        return heap.top_k(int(k))
