"""Unit tests for student_record_manager.py"""

import json
import pytest
from unittest.mock import patch, mock_open

import student_record_manager as srm


# ─────────────────────────────────────────────
#  Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def sample_students():
    return [
        {"name": "Alice", "age": 17, "grade": "A", "score": 95, "contact_email": "alice@school.edu"},
        {"name": "Bob", "age": 16, "grade": "B", "score": 82, "contact_email": "bob@school.edu"},
    ]


@pytest.fixture
def tmp_data_file(tmp_path, sample_students, monkeypatch):
    """Create a temporary students.json and point the module at it."""
    data_file = tmp_path / "students.json"
    data_file.write_text(json.dumps(sample_students))
    monkeypatch.setattr(srm, "DATA_FILE", str(data_file))
    return data_file


# ─────────────────────────────────────────────
#  Tests: load_students
# ─────────────────────────────────────────────

class TestLoadStudents:
    def test_should_return_list_of_students_when_file_exists(self, tmp_data_file, sample_students):
        result = srm.load_students()
        assert result == sample_students

    def test_should_return_empty_list_when_file_contains_empty_array(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text("[]")
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.load_students()
        assert result == []

    def test_should_raise_file_not_found_when_file_missing(self, tmp_path, monkeypatch):
        monkeypatch.setattr(srm, "DATA_FILE", str(tmp_path / "nonexistent.json"))

        with pytest.raises(FileNotFoundError):
            srm.load_students()

    def test_should_raise_json_decode_error_when_file_is_invalid_json(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text("not valid json")
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        with pytest.raises(json.JSONDecodeError):
            srm.load_students()


# ─────────────────────────────────────────────
#  Tests: save_students
# ─────────────────────────────────────────────

class TestSaveStudents:
    def test_should_write_students_to_file(self, tmp_path, monkeypatch, sample_students):
        data_file = tmp_path / "students.json"
        data_file.write_text("[]")
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        srm.save_students(sample_students)

        result = json.loads(data_file.read_text())
        assert result == sample_students

    def test_should_write_empty_list(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text('[{"name": "old"}]')
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        srm.save_students([])

        result = json.loads(data_file.read_text())
        assert result == []

    def test_should_overwrite_existing_data(self, tmp_data_file):
        new_data = [{"name": "NewStudent", "age": 14, "grade": "B"}]
        srm.save_students(new_data)

        result = json.loads(tmp_data_file.read_text())
        assert result == new_data


# ─────────────────────────────────────────────
#  Tests: add_student
# ─────────────────────────────────────────────

class TestAddStudent:
    def test_should_append_student_with_correct_fields(self, tmp_data_file, sample_students):
        srm.add_student("Charlie", "15", "C")

        students = json.loads(tmp_data_file.read_text())
        assert len(students) == len(sample_students) + 1
        added = students[-1]
        assert added["name"] == "Charlie"
        assert added["age"] == 15
        assert added["grade"] == "C"

    def test_should_calculate_years_until_graduation(self, tmp_data_file):
        srm.add_student("Dave", "14", "B")

        students = json.loads(tmp_data_file.read_text())
        added = students[-1]
        assert added["years_until_graduation"] == 4  # 18 - 14

    def test_should_handle_integer_age(self, tmp_data_file):
        srm.add_student("Eve", 16, "A")

        students = json.loads(tmp_data_file.read_text())
        added = students[-1]
        assert added["years_until_graduation"] == 2  # 18 - 16

    def test_should_raise_value_error_when_age_is_non_numeric(self, tmp_data_file):
        with pytest.raises(ValueError):
            srm.add_student("Frank", "abc", "A")

    def test_should_handle_age_zero(self, tmp_data_file):
        srm.add_student("Baby", 0, "N/A")

        students = json.loads(tmp_data_file.read_text())
        added = students[-1]
        assert added["years_until_graduation"] == 18

    def test_should_handle_age_greater_than_18(self, tmp_data_file):
        srm.add_student("Adult", 20, "A")

        students = json.loads(tmp_data_file.read_text())
        added = students[-1]
        assert added["years_until_graduation"] == -2  # 18 - 20

    def test_should_reject_empty_name(self, tmp_data_file):
        with pytest.raises(ValueError, match="Name cannot be empty"):
            srm.add_student("", 15, "B")

    def test_should_reject_whitespace_only_name(self, tmp_data_file):
        with pytest.raises(ValueError, match="Name cannot be empty"):
            srm.add_student("   ", 15, "B")

    def test_should_reject_negative_age(self, tmp_data_file):
        with pytest.raises(ValueError, match="Invalid age"):
            srm.add_student("Young", -1, "A")

    def test_should_reject_age_over_120(self, tmp_data_file):
        with pytest.raises(ValueError, match="Invalid age"):
            srm.add_student("Old", 121, "A")

    def test_should_reject_duplicate_name(self, tmp_data_file):
        with pytest.raises(ValueError, match="already exists"):
            srm.add_student("Alice", 15, "B")

    def test_should_strip_whitespace_from_name(self, tmp_data_file):
        srm.add_student("  Charlie  ", 15, "C")

        students = json.loads(tmp_data_file.read_text())
        added = students[-1]
        assert added["name"] == "Charlie"


# ─────────────────────────────────────────────
#  Tests: get_student_email
# ─────────────────────────────────────────────

class TestGetStudentEmail:
    def test_should_return_email_when_student_exists(self, tmp_data_file):
        result = srm.get_student_email("Alice")
        assert result == "alice@school.edu"

    def test_should_return_none_when_student_not_found(self, tmp_data_file):
        result = srm.get_student_email("Unknown")
        assert result is None

    def test_should_raise_key_error_when_student_has_no_email_field(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([{"name": "NoEmail", "age": 15}]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        with pytest.raises(KeyError):
            srm.get_student_email("NoEmail")

    def test_should_be_case_sensitive_for_name_lookup(self, tmp_data_file):
        result = srm.get_student_email("alice")  # lowercase
        assert result is None

    def test_should_return_first_match_when_duplicate_names_exist(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([
            {"name": "Dup", "contact_email": "first@school.edu"},
            {"name": "Dup", "contact_email": "second@school.edu"},
        ]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_student_email("Dup")
        assert result == "first@school.edu"


# ─────────────────────────────────────────────
#  Tests: update_grade
# ─────────────────────────────────────────────

class TestUpdateGrade:
    def test_should_update_grade_when_student_exists_and_grade_valid(self, tmp_data_file):
        srm.update_grade("Bob", "A")

        students = json.loads(tmp_data_file.read_text())
        bob = next(s for s in students if s["name"] == "Bob")
        assert bob["grade"] == "A"

    def test_should_raise_value_error_for_invalid_grade(self, tmp_data_file):
        with pytest.raises(ValueError, match="Invalid grade"):
            srm.update_grade("Alice", "Z")

    def test_should_raise_value_error_for_lowercase_valid_letter(self, tmp_data_file):
        with pytest.raises(ValueError):
            srm.update_grade("Alice", "a")

    def test_should_not_modify_file_when_student_not_found(self, tmp_data_file, sample_students):
        srm.update_grade("NonExistent", "A")

        students = json.loads(tmp_data_file.read_text())
        assert students == sample_students

    def test_should_accept_all_valid_grades(self, tmp_data_file):
        for grade in ["A", "B", "C", "D", "F"]:
            srm.update_grade("Alice", grade)
            students = json.loads(tmp_data_file.read_text())
            alice = next(s for s in students if s["name"] == "Alice")
            assert alice["grade"] == grade

    def test_should_raise_value_error_for_empty_string_grade(self, tmp_data_file):
        with pytest.raises(ValueError):
            srm.update_grade("Alice", "")

    def test_should_not_modify_other_students(self, tmp_data_file):
        srm.update_grade("Alice", "D")

        students = json.loads(tmp_data_file.read_text())
        bob = next(s for s in students if s["name"] == "Bob")
        assert bob["grade"] == "B"


# ─────────────────────────────────────────────
#  Tests: get_top_student
# ─────────────────────────────────────────────

class TestGetTopStudent:
    def test_should_return_student_with_highest_score(self, tmp_data_file):
        result = srm.get_top_student()
        assert result["name"] == "Alice"
        assert result["score"] == 95

    def test_should_return_none_when_no_students(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text("[]")
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_top_student()
        assert result is None

    def test_should_handle_students_without_score_field(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([
            {"name": "NoScore", "age": 15},
            {"name": "HasScore", "age": 16, "score": 50},
        ]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_top_student()
        assert result["name"] == "HasScore"

    def test_should_default_missing_score_to_zero(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([
            {"name": "A", "score": 0},
            {"name": "B"},  # no score field, defaults to 0
        ]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_top_student()
        # Both have score 0 (or default 0), first in sorted order wins
        assert result is not None

    def test_should_handle_tied_scores(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([
            {"name": "First", "score": 90},
            {"name": "Second", "score": 90},
        ]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_top_student()
        assert result["score"] == 90

    def test_should_handle_single_student(self, tmp_path, monkeypatch):
        data_file = tmp_path / "students.json"
        data_file.write_text(json.dumps([{"name": "Solo", "score": 42}]))
        monkeypatch.setattr(srm, "DATA_FILE", str(data_file))

        result = srm.get_top_student()
        assert result["name"] == "Solo"


# ─────────────────────────────────────────────
#  Tests: load_report
# ─────────────────────────────────────────────

class TestLoadReport:
    def test_should_return_file_content_when_file_exists(self, tmp_path):
        report = tmp_path / "report.txt"
        report.write_text("Grade Report\nAll students passed.")

        result = srm.load_report(str(report))
        assert result == "Grade Report\nAll students passed."

    def test_should_return_none_when_file_not_found(self):
        result = srm.load_report("nonexistent_file.txt")
        assert result is None

    def test_should_handle_empty_file(self, tmp_path):
        report = tmp_path / "empty.txt"
        report.write_text("")

        result = srm.load_report(str(report))
        assert result == ""

    def test_should_handle_file_with_special_characters(self, tmp_path):
        report = tmp_path / "special.txt"
        report.write_text("Student: Jane O'Brien - Grade: A+")

        result = srm.load_report(str(report))
        assert "O'Brien" in result

    def test_should_handle_large_file(self, tmp_path):
        report = tmp_path / "large.txt"
        content = "line\n" * 10000
        report.write_text(content)

        result = srm.load_report(str(report))
        assert len(result.splitlines()) == 10000
