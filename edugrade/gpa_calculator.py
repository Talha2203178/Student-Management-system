from edugrade.db import Database
from edugrade.grade_calculator import GradingStrategy, RUETGradingStrategy


class GPACalculator:
    def __init__(self, db=None, strategy: GradingStrategy = None):
        self.db = db or Database()
        self.strategy = strategy or RUETGradingStrategy()

    def set_strategy(self, strategy: GradingStrategy):
        self.strategy = strategy

    def calculate_gpa(self, student_id: int) -> float:
        cur = self.db.get_connection().cursor()
        cur.execute("""
            SELECT m.grade_point, COALESCE(c.credit, 3.0) AS credit
            FROM marks m
            LEFT JOIN courses c ON m.course_code = c.code
            WHERE m.student_id = ?
        """, (student_id,))
        rows = cur.fetchall()

        if not rows:
            return 0.0

        total_credits = 0.0
        weighted_points = 0.0
        for row in rows:
            credit = float(row["credit"])
            gp = float(row["grade_point"])
            if credit > 0:
                total_credits += credit
                weighted_points += credit * gp

        if total_credits == 0:
            return 0.0
        return round(weighted_points / total_credits, 2)

    def recalculate_student_grades(self, student_id: int, strategy: GradingStrategy = None):
        active_strategy = strategy or self.strategy
        conn = self.db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, total_marks FROM marks WHERE student_id = ?", (student_id,))
        rows = cur.fetchall()

        for row in rows:
            grade, gp = active_strategy.evaluate(float(row["total_marks"]))
            cur.execute(
                "UPDATE marks SET grade = ?, grade_point = ? WHERE id = ?",
                (grade, gp, row["id"])
            )
        conn.commit()
        return len(rows)

    def get_batch_stats(self) -> dict:
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT id FROM students")
        students = cur.fetchall()

        if not students:
            return {"count": 0, "avg_gpa": 0.0, "max_gpa": 0.0, "passed": 0, "failed": 0}

        gpas = []
        passed = 0
        failed = 0
        for s in students:
            gpa = self.calculate_gpa(s["id"])
            gpas.append(gpa)
            if gpa >= 2.0:
                passed += 1
            else:
                failed += 1

        return {
            "count": len(students),
            "avg_gpa": round(sum(gpas) / len(gpas), 2),
            "max_gpa": max(gpas),
            "passed": passed,
            "failed": failed
        }
