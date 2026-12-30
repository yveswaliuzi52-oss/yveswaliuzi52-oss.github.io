# School Management System (Python)

A clean, zero-dependency school management application built with **Python 3**, **OOP**, and **SQLite**.

## Features
- **Teachers**: add and list teachers with their subjects
- **Classes**: create classes, assign a lead teacher, and track student counts
- **Students**: add, search, list, and delete students
- **Grades**: record grades (`0–20`) per subject and view student transcripts
- **Attendance**: mark and view daily attendance (`present`, `absent`, `late`)
- **Dashboard**: live summary of totals, overall average grade, and attendance stats

## Structure
- `database.py` — SQLite connection and relational schema initialization
- `school_manager.py` — OOP business logic (`SchoolManager`)
- `main.py` — interactive command-line menu

## Run locally
No external packages required (uses Python's standard library only).

```bash
python main.py
```

The database file `school.db` is created automatically on first run.
