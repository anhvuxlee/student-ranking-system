"""Simple terminal UI; it contains no DSA or persistence implementation."""
from pathlib import Path
from .controller import ApplicationController


def _print_student(student):
    print(f"{student.student_id:<14} {student.full_name:<25} {student.score:>6.1f}")


def _print_header():
    print(f"{'STUDENT ID':<14} {'FULL NAME':<25} {'SCORE':>6}")
    print("-" * 48)


def run():
    try:
        app = ApplicationController()
    except Exception as error:
        print(f"Startup error: {error}")
        return 1

    while True:
        print("\n" + "=" * 54)
        print("             STUDENT RANKING SYSTEM")
        print("=" * 54)
        print("1. Add student")
        print("2. Update student")
        print("3. Delete student")
        print("4. Search student by ID (Hash Table)")
        print("5. View full ranking (Merge Sort)")
        print("6. View Top-K students (Max-Heap)")
        print("7. View all student records")
        print("0. Exit")
        choice = input("\nChoose an option: ").strip()

        try:
            if choice == "1":
                sid = input("Student ID: ")
                name = input("Full name: ")
                score = float(input("Score (0-100): "))
                app.add_student(sid, name, score)
                print("Student added and saved.")
            elif choice == "2":
                sid = input("Student ID to update: ")
                name = input("New full name (leave blank to keep): ")
                raw_score = input("New score (leave blank to keep): ").strip()
                score = None if not raw_score else float(raw_score)
                app.update_student(sid, name, score)
                print("Student updated and saved.")
            elif choice == "3":
                app.delete_student(input("Student ID to delete: "))
                print("Student deleted and saved.")
            elif choice == "4":
                student = app.search_student(input("Student ID: "))
                if student:
                    _print_header(); _print_student(student)
                else:
                    print("Student not found.")
            elif choice == "5":
                ranking = app.ranking()
                _print_header()
                for item in ranking:
                    print(f"Rank {item.rank:<8}", end="")
                    _print_student(item.student)
            elif choice == "6":
                k = int(input("Enter K: "))
                students = app.top_k(k)
                _print_header()
                for position, student in enumerate(students, 1):
                    print(f"Top {position:<9}", end="")
                    _print_student(student)
            elif choice == "7":
                _print_header()
                for student in app.manager.students:
                    _print_student(student)
            elif choice == "0":
                print("Goodbye.")
                return 0
            else:
                print("Please choose a valid menu option.")
        except (ValueError, TypeError) as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    raise SystemExit(run())
