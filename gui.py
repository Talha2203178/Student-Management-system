import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QTextEdit,
    QMessageBox, QGroupBox, QFileDialog
)
from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.course_manager import CourseManager
from edugrade.grade_calculator import (
    GradeCalculator,
    RUETGradingStrategy,
    CurvedGradingStrategy
)
from edugrade.gpa_calculator import GPACalculator
from edugrade.transcript_service import TranscriptService


class RudimentaryEduGradeUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EduGrade - Basic Prototype UI")
        self.resize(700, 720)

        self.db = Database()
        self.student_mgr = StudentManager(self.db)
        self.course_mgr = CourseManager(self.db)
        self.calc = GradeCalculator(self.db)
        self.gpa_calc = GPACalculator(self.db)
        self.transcript_svc = TranscriptService(
            self.db, self.student_mgr, self.course_mgr, self.calc, self.gpa_calc
        )

        self._setup_ui()
        self._load_students()
        self._load_courses()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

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

        box_course = QGroupBox("2. Register Course (Module 2)")
        layout_crs = QHBoxLayout(box_course)

        self.input_course_code = QLineEdit()
        self.input_course_code.setPlaceholderText("Code (e.g. CSE 3206)")
        self.input_course_title = QLineEdit()
        self.input_course_title.setPlaceholderText("Title (e.g. SE Sessional)")
        self.input_course_credit = QLineEdit("3.0")

        btn_add_course = QPushButton("Add Course")
        btn_add_course.clicked.connect(self._handle_add_course)

        layout_crs.addWidget(self.input_course_code)
        layout_crs.addWidget(self.input_course_title)
        layout_crs.addWidget(self.input_course_credit)
        layout_crs.addWidget(btn_add_course)
        layout.addWidget(box_course)

        box_marks = QGroupBox("3. Record Marks & Strategy Pattern (Module 3)")
        layout_marks = QVBoxLayout(box_marks)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Select Student:"))
        self.combo_student = QComboBox()
        row1.addWidget(self.combo_student)
        row1.addWidget(QLabel("Select Course:"))
        self.combo_course = QComboBox()
        self.combo_course.setEditable(True)
        row1.addWidget(self.combo_course)
        layout_marks.addLayout(row1)

        row2 = QHBoxLayout()
        self.input_marks = QLineEdit()
        self.input_marks.setPlaceholderText("Total Marks (0 - 100)")
        row2.addWidget(self.input_marks)

        row2.addWidget(QLabel("Grading Strategy:"))
        self.combo_strategy = QComboBox()
        self.combo_strategy.addItem("RUET Standard Scale", "ruet")
        self.combo_strategy.addItem("Curved Lenient Scale (+5 Bonus)", "curved")
        row2.addWidget(self.combo_strategy)

        btn_save_mark = QPushButton("Save Mark & Evaluate")
        btn_save_mark.clicked.connect(self._handle_save_mark)
        row2.addWidget(btn_save_mark)
        layout_marks.addLayout(row2)

        layout.addWidget(box_marks)

        box_gpa = QGroupBox("4. GPA & Batch Analytics (Module 4)")
        layout_gpa = QHBoxLayout(box_gpa)

        self.lbl_gpa = QLabel("Selected SGPA: 0.00")
        btn_recalc = QPushButton("Recalculate Using Active Strategy")
        btn_recalc.clicked.connect(self._handle_recalculate)
        btn_batch = QPushButton("Show Batch Stats")
        btn_batch.clicked.connect(self._handle_batch_stats)

        layout_gpa.addWidget(self.lbl_gpa)
        layout_gpa.addWidget(btn_recalc)
        layout_gpa.addWidget(btn_batch)
        layout.addWidget(box_gpa)

        box_report = QGroupBox("5. Transcript & Reports (Module 5 - Factory Pattern)")
        layout_rep = QVBoxLayout(box_report)

        rep_bar = QHBoxLayout()
        rep_bar.addWidget(QLabel("Format:"))
        self.combo_format = QComboBox()
        self.combo_format.addItem("Full Transcript", "transcript")
        self.combo_format.addItem("Detailed Table", "detailed")
        self.combo_format.addItem("Simple One-Liner", "simple")
        rep_bar.addWidget(self.combo_format)

        btn_gen_rep = QPushButton("Generate Report")
        btn_gen_rep.clicked.connect(self._handle_generate_report)
        rep_bar.addWidget(btn_gen_rep)

        btn_export = QPushButton("Export .txt")
        btn_export.clicked.connect(self._handle_export_transcript)
        rep_bar.addWidget(btn_export)

        layout_rep.addLayout(rep_bar)

        self.txt_output = QTextEdit()
        self.txt_output.setReadOnly(True)
        layout_rep.addWidget(self.txt_output)

        layout.addWidget(box_report)

    def _get_selected_strategy(self):
        strat_choice = self.combo_strategy.currentData()
        return RUETGradingStrategy() if strat_choice == "ruet" else CurvedGradingStrategy()

    def _load_students(self):
        students = self.student_mgr.get_students()
        self.combo_student.clear()
        for s in students:
            self.combo_student.addItem(f"{s['roll']} - {s['name']}", s["id"])

    def _load_courses(self):
        courses = self.course_mgr.get_courses()
        self.combo_course.clear()
        for c in courses:
            self.combo_course.addItem(c["code"])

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
            self.combo_student.setCurrentIndex(self.combo_student.count() - 1)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_add_course(self):
        code = self.input_course_code.text().strip()
        title = self.input_course_title.text().strip()
        credit_str = self.input_course_credit.text().strip()

        if not code or not title or not credit_str:
            QMessageBox.warning(self, "Validation Error", "Code, Title, and Credit are required.")
            return

        try:
            self.course_mgr.add_course(code, title, float(credit_str))
            QMessageBox.information(self, "Success", f"Added course {code.upper()}!")
            self.input_course_code.clear()
            self.input_course_title.clear()
            self._load_courses()
            self.combo_course.setCurrentIndex(self.combo_course.count() - 1)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_save_mark(self):
        student_id = self.combo_student.currentData()
        course_code = self.combo_course.currentText().strip()
        marks_str = self.input_marks.text().strip()

        if not student_id:
            QMessageBox.warning(self, "Error", "Please select a student first.")
            return
        if not course_code or not marks_str:
            QMessageBox.warning(self, "Error", "Course code and marks are required.")
            return

        try:
            marks = float(marks_str)
            strategy = self._get_selected_strategy()
            self.calc.record_marks(student_id, course_code, marks, strategy=strategy)
            grade, gp = strategy.evaluate(marks)

            QMessageBox.information(
                self,
                "Marks Recorded",
                f"Course: {course_code}\nMarks: {marks}\nGrade: {grade} (GP: {gp:.2f})"
            )
            self.input_marks.clear()
            self._handle_generate_report()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_recalculate(self):
        student_id = self.combo_student.currentData()
        if not student_id:
            QMessageBox.warning(self, "Error", "Please select a student first.")
            return

        strategy = self._get_selected_strategy()
        updated = self.gpa_calc.recalculate_student_grades(student_id, strategy)
        QMessageBox.information(self, "Recalculated", f"Updated {updated} grade record(s).")
        self._handle_generate_report()

    def _handle_batch_stats(self):
        stats = self.gpa_calc.get_batch_stats()
        msg = (
            f"Total Students: {stats['count']}\n"
            f"Average GPA: {stats['avg_gpa']:.2f}\n"
            f"Highest GPA: {stats['max_gpa']:.2f}\n"
            f"Passed (>= 2.0): {stats['passed']}\n"
            f"Probation / Failed: {stats['failed']}"
        )
        QMessageBox.information(self, "Batch Statistics", msg)

    def _handle_generate_report(self):
        student_id = self.combo_student.currentData()
        if not student_id:
            return

        gpa = self.gpa_calc.calculate_gpa(student_id)
        self.lbl_gpa.setText(f"Selected SGPA: {gpa:.2f}")

        grades = self.calc.get_student_grades(student_id)
        if not grades:
            self.txt_output.setText("No marks recorded yet for this student.")
            return

        fmt = self.combo_format.currentData()
        output_text = self.transcript_svc.generate_transcript(student_id, fmt)
        self.txt_output.setText(output_text)

    def _handle_export_transcript(self):
        student_id = self.combo_student.currentData()
        if not student_id:
            QMessageBox.warning(self, "Error", "Please select a student first.")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Export Transcript", "transcript.txt", "Text Files (*.txt)")
        if file_path:
            fmt = self.combo_format.currentData()
            self.transcript_svc.export_transcript(student_id, file_path, fmt)
            QMessageBox.information(self, "Exported", f"Transcript saved to {file_path}")


def run_ui():
    app = QApplication(sys.argv)
    window = RudimentaryEduGradeUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_ui()
