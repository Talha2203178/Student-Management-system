#!/usr/bin/env python3
from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.course_manager import CourseManager
from edugrade.grade_calculator import (
    GradeCalculator,
    RUETGradingStrategy,
    CurvedGradingStrategy,
    GradeReportFactory
)
from edugrade.gpa_calculator import GPACalculator
from edugrade.transcript_service import TranscriptService


def main():
    print("==================================================")
    print("   EduGrade: Academic Grading Engine (CLI Demo)")
    print("   Author: Talha (Roll: 2203178, RUET CSE)")
    print("==================================================")

    db = Database()
    student_mgr = StudentManager(db)
    course_mgr = CourseManager(db)
    calc = GradeCalculator(db)
    gpa_calc = GPACalculator(db)
    transcript_svc = TranscriptService(db, student_mgr, course_mgr, calc, gpa_calc)

    existing = student_mgr.get_student_by_roll("2203178")
    if not existing:
        sid = student_mgr.add_student("2203178", "Talha", "CSE")
        print(f"[+] Registered student: 2203178 (ID: {sid})")
        student = student_mgr.get_student_by_roll("2203178")
    else:
        sid = existing["id"]
        student = existing
        print(f"[*] Found existing student: {student['roll']} - {student['name']}")

    for code, title, credit in [("CSE 3206", "SE Sessional", 1.5), ("CSE 3201", "Operating Systems", 3.0)]:
        if not course_mgr.get_course_by_code(code):
            course_mgr.add_course(code, title, credit)

    grades = calc.get_student_grades(sid)
    if not grades:
        calc.record_marks(sid, "CSE 3206", 86.0)
        calc.record_marks(sid, "CSE 3201", 72.0)
        grades = calc.get_student_grades(sid)
        print("[+] Recorded sample marks for CSE 3206 & CSE 3201")

    print("\n--- Strategy Pattern Demonstration ---")
    sample_mark = 76.0
    r_grade, r_gp = RUETGradingStrategy().evaluate(sample_mark)
    c_grade, c_gp = CurvedGradingStrategy().evaluate(sample_mark)
    print(f"Test Mark: {sample_mark}")
    print(f" -> RUET Standard Scale : Grade = {r_grade}, GP = {r_gp}")
    print(f" -> Curved (+5%) Scale  : Grade = {c_grade}, GP = {c_gp}")

    print("\n--- GPA & Batch Stats (Module 4) ---")
    print(f"Student SGPA: {gpa_calc.calculate_gpa(sid):.2f}")
    print(f"Batch Stats : {gpa_calc.get_batch_stats()}")

    print("\n--- Factory Pattern Demonstration (Transcript & Reports) ---")
    print(transcript_svc.generate_transcript(sid, "transcript"))

    simple_report = GradeReportFactory.get_report("simple")
    print("\nSummary Format:")
    print(simple_report.format(student, grades))
    print("\n[Done] All 5 modules executed successfully.")


if __name__ == "__main__":
    main()
