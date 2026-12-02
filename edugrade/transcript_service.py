from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.course_manager import CourseManager
from edugrade.grade_calculator import GradeCalculator, GradeReportFactory
from edugrade.gpa_calculator import GPACalculator


class TranscriptService:
    def __init__(self, db=None, student_mgr=None, course_mgr=None, grade_calc=None, gpa_calc=None):
        self.db = db or Database()
        self.student_mgr = student_mgr or StudentManager(self.db)
        self.course_mgr = course_mgr or CourseManager(self.db)
        self.grade_calc = grade_calc or GradeCalculator(self.db)
        self.gpa_calc = gpa_calc or GPACalculator(self.db)

    def generate_transcript(self, student_id: int, report_type: str = "transcript") -> str:
        students = self.student_mgr.get_students()
        student = next((s for s in students if s["id"] == student_id), None)
        if not student:
            raise ValueError(f"Student with ID {student_id} not found")

        grades = self.grade_calc.get_student_grades(student_id)
        credits_map = {c["code"]: c["credit"] for c in self.course_mgr.get_courses()}
        enriched = [
            {**g, "credit": credits_map.get(g["course_code"], 3.0)}
            for g in grades
        ]

        gpa = self.gpa_calc.calculate_gpa(student_id)
        student_data = {**student, "gpa": gpa}

        report = GradeReportFactory.get_report(report_type)
        return report.format(student_data, enriched)

    def export_transcript(self, student_id: int, file_path: str, report_type: str = "transcript") -> str:
        content = self.generate_transcript(student_id, report_type)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return file_path
