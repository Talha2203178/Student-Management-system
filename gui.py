"""Rudimentary UI for EduGrade Prototype
Branch: feature/rudimentary-ui
Connects directly to the existing 2 core modules without modifying them.
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QTextEdit,
    QMessageBox, QGroupBox
)
from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.grade_calculator import (
    GradeCalculator,
    RUETGradingStrategy,
    CurvedGradingStrategy,
    GradeReportFactory
)


class RudimentaryEduGradeUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EduGrade - Basic Prototype UI")
        self.resize(650, 600)

        # Core Backend instances (using existing modules)
        self.db = Database()
        self.student_mgr = StudentManager(self.db)
        self.calc = GradeCalculator(self.db)

        self._setup_ui()
        self._load_students()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # ---------------- Section 1: Student Management ----------------
        box_student = QGroupBox("1. Register Student (Module 1)")
        layout_stu = QHBoxLayout(box_student)

        self.input_roll = QLineEdit()
        self.input_roll.setPlaceholderText("Roll (e.g. 2203178)")
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Name (e.g. Talha)")
        self.input_dept = QLineEdit("CSE")

        btn_add_student = QPushButton("Add Student")
        btn_add_student.clicked.connect(self._handle_add_student)

        layout_stu.addWidget(self.input_roll)
        layout_stu.addWidget(self.input_name)
        layout_stu.addWidget(self.input_dept)
        layout_stu.addWidget(btn_add_student)
        layout.addWidget(box_student)

        # ---------------- Section 2: Marks & Strategy Pattern ----------------
        box_marks = QGroupBox("2. Record Marks & Strategy Pattern (Module 2)")
        layout_marks = QVBoxLayout(box_marks)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Select Student:"))
        self.combo_student = QComboBox()
        row1.addWidget(self.combo_student)
        layout_marks.addLayout(row1)

        row2 = QHBoxLayout()
        self.input_course = QLineEdit()
        self.input_course.setPlaceholderText("Course Code (e.g. CSE 3206)")
        self.input_marks = QLineEdit()
        self.input_marks.setPlaceholderText("Total Marks (0 - 100)")

        row2.addWidget(self.input_course)
        row2.addWidget(self.input_marks)
        layout_marks.addLayout(row2)

        row3 = QHBoxLayout()
        row3.addWidget(QLabel("Grading Strategy:"))
        self.combo_strategy = QComboBox()
        self.combo_strategy.addItem("RUET Standard Scale", "ruet")
        self.combo_strategy.addItem("Curved Lenient Scale (+5 Bonus)", "curved")
        row3.addWidget(self.combo_strategy)

        btn_save_mark = QPushButton("Save Mark & Evaluate")
        btn_save_mark.clicked.connect(self._handle_save_mark)
        row3.addWidget(btn_save_mark)
        layout_marks.addLayout(row3)

        layout.addWidget(box_marks)

        # ---------------- Section 3: Reports & Factory Pattern ----------------
        box_report = QGroupBox("3. Generate Report (Factory Pattern)")
        layout_rep = QVBoxLayout(box_report)

        rep_bar = QHBoxLayout()
        rep_bar.addWidget(QLabel("Format:"))
        self.combo_format = QComboBox()
        self.combo_format.addItem("Detailed Table", "detailed")
        self.combo_format.addItem("Simple One-Liner", "simple")
        rep_bar.addWidget(self.combo_format)

        btn_gen_rep = QPushButton("Generate Report")
        btn_gen_rep.clicked.connect(self._handle_generate_report)
        rep_bar.addWidget(btn_gen_rep)
        layout_rep.addLayout(rep_bar)

        self.txt_output = QTextEdit()
        self.txt_output.setReadOnly(True)
        layout_rep.addWidget(self.txt_output)

        layout.addWidget(box_report)

    def _load_students(self):
        """Populates the student combo dropdown from the database."""
        students = self.student_mgr.get_students()
        self.combo_student.clear()
        for s in students:
            self.combo_student.addItem(f"{s['roll']} - {s['name']}", s["id"])

    def _handle_add_student(self):
        roll = self.input_roll.text().strip()
        name = self.input_name.text().strip()
        dept = self.input_dept.text().strip()

        if not roll or not name:
            QMessageBox.warning(self, "Validation Error", "Roll and Name cannot be empty.")
            return

        try:
            self.student_mgr.add_student(roll, name, dept)
            QMessageBox.information(self, "Success", f"Registered student {roll}!")
            self.input_roll.clear()
            self.input_name.clear()
            self._load_students()
            # Select the newly added student
            self.combo_student.setCurrentIndex(self.combo_student.count() - 1)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_save_mark(self):
        student_id = self.combo_student.currentData()
        course_code = self.input_course.text().strip()
        marks_str = self.input_marks.text().strip()

        if not student_id:
            QMessageBox.warning(self, "Error", "Please select a student first.")
            return
        if not course_code or not marks_str:
            QMessageBox.warning(self, "Error", "Course code and marks are required.")
            return

        try:
            marks = float(marks_str)
            # Pick Strategy
            strat_choice = self.combo_strategy.currentData()
            strategy = RUETGradingStrategy() if strat_choice == "ruet" else CurvedGradingStrategy()

            # Record in DB using strategy
            self.calc.record_marks(student_id, course_code, marks, strategy=strategy)
            grade, gp = strategy.evaluate(marks)

            QMessageBox.information(
                self,
                "Marks Recorded",
                f"Course: {course_code}\nMarks: {marks}\nGrade: {grade} (GP: {gp:.2f})"
            )
            self.input_course.clear()
            self.input_marks.clear()
            self._handle_generate_report()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_generate_report(self):
        student_id = self.combo_student.currentData()
        if not student_id:
            return

        # Fetch student and marks
        students = self.student_mgr.get_students()
        student = next((s for s in students if s["id"] == student_id), None)
        if not student:
            return

        grades = self.calc.get_student_grades(student_id)
        if not grades:
            self.txt_output.setText("No marks recorded yet for this student.")
            return

        # Use Factory Pattern
        fmt = self.combo_format.currentData()
        report_generator = GradeReportFactory.get_report(fmt)
        output_text = report_generator.format(student, grades)

        self.txt_output.setText(output_text)


def run_ui():
    app = QApplication(sys.argv)
    window = RudimentaryEduGradeUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_ui()
