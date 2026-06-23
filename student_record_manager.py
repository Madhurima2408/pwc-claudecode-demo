"""Student Record Manager"""

import json
import os

DATA_FILE = "students.json"


# ─────────────────────────────────────────────
#  Helper: Load all records from file
# ─────────────────────────────────────────────
def load_students():
    """Read student records from JSON file."""
    with open(DATA_FILE, "r") as f:
        return json.load(f)


# ─────────────────────────────────────────────
#  Helper: Save all records to file
# ─────────────────────────────────────────────
def save_students(students):
    """Write student records to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(students, f, indent=2)


# ─────────────────────────────────────────────
#  Feature 1: Add a new student
# ─────────────────────────────────────────────
def add_student(name, age, grade):
    """Add a student record with input validation.

    Raises ValueError for empty names, invalid ages, or duplicate names.
    """
    if not name or not name.strip():
        raise ValueError("Name cannot be empty.")

    name = name.strip()

    age = int(age)
    if age < 0 or age > 120:
        raise ValueError(f"Invalid age {age}. Must be between 0 and 120.")

    students = load_students()

    if any(s["name"] == name for s in students):
        raise ValueError(f"Student '{name}' already exists.")

    years_left = 18 - age

    new_student = {
        "name": name,
        "age": age,
        "grade": grade,
        "years_until_graduation": years_left
    }
    students.append(new_student)
    save_students(students)
    print(f"✅ Student '{name}' added successfully.")


# ─────────────────────────────────────────────
#  Feature 2: Look up a student's email
# ─────────────────────────────────────────────
def get_student_email(name):
    """Return the email address for a given student name."""
    students = load_students()

    for student in students:
        if student["name"] == name:
            return student["contact_email"]

    print(f"⚠️  Student '{name}' not found.")
    return None


# ─────────────────────────────────────────────
#  Feature 3: Update a student's grade
# ─────────────────────────────────────────────
def update_grade(name, new_grade):
    """Update grade; only letter grades A-F are accepted."""
    valid_grades = ["A", "B", "C", "D", "F"]
    students = load_students()

    if new_grade not in valid_grades:
        raise ValueError(f"Invalid grade '{new_grade}'. Must be one of {valid_grades}")

    for student in students:
        if student["name"] == name:
            student["grade"] = new_grade
            save_students(students)
            print(f"✅ Grade updated for '{name}'.")
            return

    print(f"⚠️  Student '{name}' not found.")


# ─────────────────────────────────────────────
#  Feature 4: Get the top-scoring student
# ─────────────────────────────────────────────
def get_top_student():
    """Return the student with the highest score."""
    students = load_students()

    # Sort students by score descending
    sorted_students = sorted(students, key=lambda s: s.get("score", 0), reverse=True)

    if not sorted_students:
        print("⚠️  No students found.")
        return None
    top = sorted_students[0]
    print(f"🏆 Top student: {top['name']} with score {top.get('score', 'N/A')}")
    return top


# ─────────────────────────────────────────────
#  Feature 5: Load a report from a backup file
# ─────────────────────────────────────────────
def load_report(filename):
    """Read and print a plain-text report file."""
    try:
        with open(filename, "r") as f:
            content = f.read()
        print(content)
        return content
    except FileNotFoundError:
        print(f"⚠️  File '{filename}' not found.")
        return None


# ─────────────────────────────────────────────
#  Demo: Run all features
# ─────────────────────────────────────────────
def main():
    # Create a fresh data file for the demo
    initial_data = [
        {"name": "Alice", "age": 17, "grade": "A", "score": 95, "contact_email": "alice@school.edu"},
        {"name": "Bob",   "age": 16, "grade": "B", "score": 82, "contact_email": "bob@school.edu"},
    ]
    save_students(initial_data)
    print("📂 Data file created.\n")

    print("── Test 1: Add student ──")
    add_student("Charlie", "15", "C")

    print("\n── Test 2: Get email ──")
    get_student_email("Alice")

    print("\n── Test 3: Update grade ──")
    update_grade("Bob", "A")

    print("\n── Test 4: Top student ──")
    save_students([])
    get_top_student()

    print("\n── Test 5: Load report ──")
    load_report("missing_report.txt")


if __name__ == "__main__":
    main()
