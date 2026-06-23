# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A single-module Python application (`student_record_manager.py`) that manages student records using JSON file storage. Originally a bug-fixing lab exercise — all intentional bugs have been resolved. A planned migration to SQLite is documented in `.claude/plans/`.

## Commands

```bash
# Run the program
python student_record_manager.py

# Run tests
pytest

# Run a single test class or method
pytest test_student_record_manager.py::TestAddStudent
pytest test_student_record_manager.py::TestAddStudent::test_should_calculate_years_until_graduation
```

## Architecture

- **`student_record_manager.py`** — All application logic: CRUD operations on student records stored in `students.json`, plus a file-based report reader.
- **`test_student_record_manager.py`** — pytest suite using `tmp_path` and `monkeypatch` to isolate tests from the real data file.
- **`students.json`** — Runtime data file, created/overwritten by `main()`. Not source-controlled state.

## Key Conventions

- Tests use `monkeypatch.setattr(srm, "DATA_FILE", ...)` to redirect I/O to `tmp_path` — never touch the real `students.json` in tests.
- The `age` parameter in `add_student()` may arrive as a string; it's converted with `int(age)` before arithmetic.
- `load_report()` is intentionally file-based (not part of the student data layer).

## Windows Environment Note

Console output uses emoji characters. Set `$env:PYTHONIOENCODING = "utf-8"` in PowerShell before running if you encounter `UnicodeEncodeError` on Windows.
