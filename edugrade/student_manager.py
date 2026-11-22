# Module 1: Student Management
from edugrade.db import Database

class StudentManager:
    """Manages student records in SQLite."""
    def __init__(self, db=None):
        self.db = db or Database()

    def add_student(self, roll: str, name: str, dept: str = "CSE"):
        roll = roll.strip()
        name = name.strip()
        if not roll or not name:
            raise ValueError("Roll and name cannot be empty")

        cur = self.db.get_connection().cursor()
        cur.execute("SELECT id FROM students WHERE roll = ?", (roll,))
        if cur.fetchone():
            raise ValueError(f"Student with roll '{roll}' already exists")

        cur.execute("INSERT INTO students (roll, name, dept) VALUES (?, ?, ?)", (roll, name, dept))
        self.db.get_connection().commit()
        return cur.lastrowid

    def get_students(self):
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT * FROM students ORDER BY roll ASC")
        return [dict(row) for row in cur.fetchall()]

    def get_student_by_roll(self, roll: str):
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT * FROM students WHERE roll = ?", (roll.strip(),))
        row = cur.fetchone()
        return dict(row) if row else None

    # TODO: Add delete student feature
    # TODO: Add student email and phone fields
