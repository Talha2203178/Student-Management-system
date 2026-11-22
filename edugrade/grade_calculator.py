# Module 2: Grade Calculation & Evaluation
# Design Patterns:
# - Strategy Pattern (Behavioral): RUETGradingStrategy vs CurvedGradingStrategy
# - Factory Pattern (Creational): GradeReportFactory
from edugrade.db import Database


# --- Strategy Pattern (Behavioral) ---
class GradingStrategy:
    def evaluate(self, marks: float):
        raise NotImplementedError


class RUETGradingStrategy(GradingStrategy):
    """Standard RUET Grading Scale"""
    def evaluate(self, marks: float):
        if marks >= 80:
            return "A+", 4.00
        elif marks >= 75:
            return "A", 3.75
        elif marks >= 70:
            return "A-", 3.50
        elif marks >= 65:
            return "B+", 3.25
        elif marks >= 60:
            return "B", 3.00
        elif marks >= 55:
            return "B-", 2.75
        elif marks >= 50:
            return "C+", 2.50
        elif marks >= 45:
            return "C", 2.25
        elif marks >= 40:
            return "D", 2.00
        else:
            return "F", 0.00


class CurvedGradingStrategy(GradingStrategy):
    """Curved scale: adds a 5 mark curve (capped at 100)"""
    def evaluate(self, marks: float):
        curved = min(100.0, marks + 5.0)
        if curved >= 80:
            return "A+", 4.00
        elif curved >= 75:
            return "A", 3.75
        elif curved >= 70:
            return "A-", 3.50
        elif curved >= 65:
            return "B+", 3.25
        elif curved >= 60:
            return "B", 3.00
        elif curved >= 55:
            return "B-", 2.75
        elif curved >= 50:
            return "C+", 2.50
        elif curved >= 45:
            return "C", 2.25
        elif curved >= 40:
            return "D", 2.00
        else:
            return "F", 0.00


# --- Factory Pattern (Creational) ---
class GradeReport:
    """Product Interface: Base class for all report formats."""
    def format(self, student_info: dict, grades: list) -> str:
        raise NotImplementedError


class DetailedReport(GradeReport):
    """Concrete Product 1: Detailed tabular report."""
    def format(self, student_info: dict, grades: list) -> str:
        lines = [
            f"--- GRADE REPORT: {student_info['name']} ({student_info['roll']}) ---",
            f"{'Course':<12} {'Marks':<10} {'Grade':<8} {'GP':<5}",
            "-" * 40
        ]
        for g in grades:
            lines.append(f"{g['course_code']:<12} {g['total_marks']:<10.1f} {g['grade']:<8} {g['grade_point']:<5.2f}")
        lines.append("-" * 40)
        return "\n".join(lines)


class SimpleReport(GradeReport):
    """Concrete Product 2: Single-line summary report."""
    def format(self, student_info: dict, grades: list) -> str:
        summary = ", ".join([f"{g['course_code']}: {g['grade']}" for g in grades])
        return f"[{student_info['roll']} - {student_info['name']}] -> {summary}"


class GradeReportFactory:
    """Factory: Instantiates and returns the appropriate GradeReport product."""
    @staticmethod
    def get_report(report_type="detailed") -> GradeReport:
        if report_type == "detailed":
            return DetailedReport()
        elif report_type == "simple":
            return SimpleReport()
        else:
            raise ValueError(f"Unknown report type: {report_type}")


# --- Module 2 Class ---
class GradeCalculator:
    def __init__(self, db=None, default_strategy=None):
        self.db = db or Database()
        self.strategy = default_strategy or RUETGradingStrategy()

    def record_marks(self, student_id: int, course_code: str, marks: float, strategy=None):
        marks = float(marks)
        if marks < 0 or marks > 100:
            raise ValueError("Marks must be between 0 and 100")

        strat = strategy or self.strategy
        grade, gp = strat.evaluate(marks)

        cur = self.db.get_connection().cursor()
        cur.execute("""
            INSERT INTO marks (student_id, course_code, total_marks, grade, grade_point)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, course_code.strip().upper(), marks, grade, gp))
        self.db.get_connection().commit()
        return cur.lastrowid

    def get_student_grades(self, student_id: int):
        cur = self.db.get_connection().cursor()
        cur.execute("SELECT * FROM marks WHERE student_id = ?", (student_id,))
        return [dict(row) for row in cur.fetchall()]

    # TODO: Add course credit weights (need Course Module 3)
    # TODO: Build desktop UI tab for marks entry
