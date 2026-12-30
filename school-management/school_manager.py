"""Core business logic for the School Management System."""

from pathlib import Path
from database import DB_PATH, get_connection, init_db


class SchoolManager:
    """Manage teachers, classes, students, grades, and attendance."""

    def __init__(self, db_path: Path | str = DB_PATH) -> None:
        self.db_path = db_path
        init_db(self.db_path)

    # --- Teachers ---
    def add_teacher(self, full_name: str, subject: str, email: str | None = None) -> int:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO teachers (full_name, subject, email) VALUES (?, ?, ?)",
                (full_name.strip(), subject.strip(), email.strip() if email else None),
            )
            return int(cursor.lastrowid)

    def list_teachers(self) -> list[dict]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute("SELECT * FROM teachers ORDER BY full_name").fetchall()
            return [dict(row) for row in rows]

    # --- Classes ---
    def add_class(self, name: str, level: str, teacher_id: int | None = None) -> int:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO classes (name, level, teacher_id) VALUES (?, ?, ?)",
                (name.strip(), level.strip(), teacher_id),
            )
            return int(cursor.lastrowid)

    def list_classes(self) -> list[dict]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT c.id, c.name, c.level, t.full_name AS teacher_name,
                       COUNT(s.id) AS student_count
                FROM classes c
                LEFT JOIN teachers t ON t.id = c.teacher_id
                LEFT JOIN students s ON s.class_id = c.id
                GROUP BY c.id
                ORDER BY c.name
                """
            ).fetchall()
            return [dict(row) for row in rows]

    # --- Students ---
    def add_student(
        self, full_name: str, email: str | None = None, class_id: int | None = None
    ) -> int:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO students (full_name, email, class_id) VALUES (?, ?, ?)",
                (full_name.strip(), email.strip() if email else None, class_id),
            )
            return int(cursor.lastrowid)

    def list_students(self, search: str = "") -> list[dict]:
        pattern = f"%{search.strip()}%"
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT s.id, s.full_name, s.email, c.name AS class_name
                FROM students s
                LEFT JOIN classes c ON c.id = s.class_id
                WHERE s.full_name LIKE ? OR COALESCE(s.email, '') LIKE ?
                ORDER BY s.full_name
                """,
                (pattern, pattern),
            ).fetchall()
            return [dict(row) for row in rows]

    def delete_student(self, student_id: int) -> bool:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
            return cursor.rowcount > 0

    # --- Grades ---
    def record_grade(self, student_id: int, subject: str, score: float) -> int:
        if not (0 <= score <= 20):
            raise ValueError("La note doit être comprise entre 0 et 20.")
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO grades (student_id, subject, score) VALUES (?, ?, ?)",
                (student_id, subject.strip(), score),
            )
            return int(cursor.lastrowid)

    def get_student_grades(self, student_id: int) -> list[dict]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT subject, score, recorded_at
                FROM grades
                WHERE student_id = ?
                ORDER BY recorded_at DESC
                """,
                (student_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    # --- Attendance ---
    def mark_attendance(self, student_id: int, date: str, status: str) -> None:
        normalized = status.strip().lower()
        if normalized not in {"present", "absent", "late"}:
            raise ValueError("Statut invalide : utilisez 'present', 'absent' ou 'late'.")
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO attendance (student_id, date, status)
                VALUES (?, ?, ?)
                ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status
                """,
                (student_id, date.strip(), normalized),
            )

    def get_student_attendance(self, student_id: int) -> list[dict]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                "SELECT date, status FROM attendance WHERE student_id = ? ORDER BY date DESC",
                (student_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    # --- Dashboard ---
    def get_dashboard_summary(self) -> dict:
        with get_connection(self.db_path) as conn:
            total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            total_teachers = conn.execute("SELECT COUNT(*) FROM teachers").fetchone()[0]
            total_classes = conn.execute("SELECT COUNT(*) FROM classes").fetchone()[0]
            avg_score = conn.execute("SELECT AVG(score) FROM grades").fetchone()[0]
            attendance_rows = conn.execute(
                "SELECT status, COUNT(*) AS count FROM attendance GROUP BY status"
            ).fetchall()
            attendance_counts = {row["status"]: row["count"] for row in attendance_rows}
            return {
                "students": total_students,
                "teachers": total_teachers,
                "classes": total_classes,
                "average_grade": round(avg_score, 2) if avg_score is not None else None,
                "attendance": {
                    "present": attendance_counts.get("present", 0),
                    "absent": attendance_counts.get("absent", 0),
                    "late": attendance_counts.get("late", 0),
                },
            }
