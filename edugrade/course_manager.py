from edugrade.db import Database


class CourseManager:
    def __init__(self, db=None):
        self.db = db or Database()

    def add_course(self, code: str, title: str, credit: float):
        code = code.strip().upper()
        title = title.strip()
        credit = float(credit)

        if not code or not title:
            raise ValueError("Course code and title cannot be empty")
        if credit <= 0:
            raise ValueError("Course credit must be greater than 0")

        cur = self.db.get_connection().cursor()
        cur.execute("SELECT id FROM courses WHERE code = ?", (code,))
        if cur.fetchone():
            raise ValueError(f"Course '{code}' already exists")

        cur.execute("INSERT INTO courses (code, title, credit) VALUES (?, ?, ?)", (code, title, credit))
        self.db.get_connection().commit()
        return cur.lastrowid

    def get_courses(self):
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT * FROM courses ORDER BY code ASC")
        return [dict(row) for row in cur.fetchall()]

    def get_course_by_code(self, code: str):
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT * FROM courses WHERE code = ?", (code.strip().upper(),))
        row = cur.fetchone()
        return dict(row) if row else None
