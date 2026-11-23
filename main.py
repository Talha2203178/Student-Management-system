#!/usr/bin/env python3
from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.grade_calculator import (
    GradeCalculator,
    RUETGradingStrategy,
    CurvedGradingStrategy,
    GradeReportFactory
)

def main():
    print("==================================================")
    print("   EduGrade: Academic Grading Engine (CLI Demo)")
    print("   Author: Talha (Roll: 2203178, RUET CSE)")
    print("==================================================")

    db = Database()
    student_mgr = StudentManager(db)
    calc = GradeCalculator(db)

    existing = student_mgr.get_student_by_roll("2203178")
    if not existing:
        sid = student_mgr.add_student("2203178", "Talha", "CSE")
        print(f"[+] Registered student: 2203178 (ID: {sid})")
        student = student_mgr.get_student_by_roll("2203178")
    else:
        sid = existing["id"]
        student = existing
        print(f"[*] Found existing student: {student['roll']} - {student['name']}")

    grades = calc.get_student_grades(sid)
    if not grades:
        calc.record_marks(sid, "CSE 3206", 86.0)
        calc.record_marks(sid, "CSE 3201", 72.0)
        grades = calc.get_student_grades(sid)
        print("[+] Recorded sample marks for CSE 3206 & CSE 3201")

    print("\n--- Strategy Pattern Demonstration ---")
    ruet_strat = RUETGradingStrategy()
    curved_strat = CurvedGradingStrategy()
    sample_mark = 76.0
    r_grade, r_gp = ruet_strat.evaluate(sample_mark)
    c_grade, c_gp = curved_strat.evaluate(sample_mark)
    print(f"Test Mark: {sample_mark}")
    print(f" -> RUET Standard Scale : Grade = {r_grade}, GP = {r_gp}")
    print(f" -> Curved (+5%) Scale  : Grade = {c_grade}, GP = {c_gp}")

    print("\n--- Factory Pattern Demonstration (Reports) ---")
    detailed_report = GradeReportFactory.get_report("detailed")
    print(detailed_report.format(student, grades))

    simple_report = GradeReportFactory.get_report("simple")
    print("\nSummary Format:")
    print(simple_report.format(student, grades))
    print("\n[Done] Core logic executed successfully (GUI scheduled for future).")

if __name__ == "__main__":
    main()
