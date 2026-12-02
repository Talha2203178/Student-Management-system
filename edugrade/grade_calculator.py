from edugrade.db import Database


class GradingStrategy:
    def evaluate(self, marks: float):
        raise NotImplementedError


class RUETGradingStrategy(GradingStrategy):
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


class GradeReport:
    def format(self, student_info: dict, grades: list) -> str:
        raise NotImplementedError


class DetailedReport(GradeReport):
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
    def format(self, student_info: dict, grades: list) -> str:
        summary = ", ".join([f"{g['course_code']}: {g['grade']}" for g in grades])
        return f"[{student_info['roll']} - {student_info['name']}] -> {summary}"


class TranscriptReport(GradeReport):
    def format(self, student_info: dict, grades: list) -> str:
        gpa = float(student_info.get("gpa", 0.0))
        dept = student_info.get("dept", "CSE")
        status = "PASSED" if gpa >= 2.0 else "PROBATION"
        lines = [
            "================================================",
            "       RUET ACADEMIC TRANSCRIPT (OFFLINE)",
            "================================================",
            f"Name: {student_info['name']}  |  Roll: {student_info['roll']}  |  Dept: {dept}",
            "-" * 48,
            f"{'Course':<12} {'Credit':<8} {'Marks':<8} {'Grade':<7} {'GP':<5}",
            "-" * 48,
        ]
        total_credits = 0.0
        for g in grades:
            cr = float(g.get("credit", 3.0))
            total_credits += cr
            lines.append(
                f"{g['course_code']:<12} {cr:<8.1f} {g['total_marks']:<8.1f} {g['grade']:<7} {g['grade_point']:<5.2f}"
            )
        lines.append("-" * 48)
        lines.append(f"Total Credits: {total_credits:.1f}  |  SGPA: {gpa:.2f}  |  Status: {status}")
        lines.append("================================================")
        return "\n".join(lines)


class GradeReportFactory:
    @staticmethod
    def get_report(report_type="detailed") -> GradeReport:
        if report_type == "detailed":
            return DetailedReport()
        elif report_type == "simple":
            return SimpleReport()
        elif report_type == "transcript":
            return TranscriptReport()
        else:
            raise ValueError(f"Unknown report type: {report_type}")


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
