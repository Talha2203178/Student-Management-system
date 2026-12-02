import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QLineEdit, QPushButton, QComboBox, QTextEdit,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog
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
        self.setWindowTitle("EduGrade - Prototype UI")
        self.resize(750, 520)

        self.db = Database()
        self.student_mgr = StudentManager(self.db)
        self.course_mgr = CourseManager(self.db)
        self.calc = GradeCalculator(self.db)
        self.gpa_calc = GPACalculator(self.db)
        self.transcript_svc = TranscriptService(
            self.db, self.student_mgr, self.course_mgr, self.calc, self.gpa_calc
        )

        self._setup_ui()
        self._refresh_all()

    def _setup_ui(self):
        root_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        root_layout.addWidget(self.tabs)

        self.tab_students = QWidget()
        self.tab_courses = QWidget()
        self.tab_marks = QWidget()
        self.tab_gpa = QWidget()
        self.tab_transcripts = QWidget()

        self.tabs.addTab(self.tab_students, "1. Students")
        self.tabs.addTab(self.tab_courses, "2. Courses")
        self.tabs.addTab(self.tab_marks, "3. Marks")
        self.tabs.addTab(self.tab_gpa, "4. GPA & Stats")
        self.tabs.addTab(self.tab_transcripts, "5. Transcripts")

        self._build_students_tab()
        self._build_courses_tab()
        self._build_marks_tab()
        self._build_gpa_tab()
        self._build_transcripts_tab()

        self.tabs.currentChanged.connect(self._on_tab_changed)

    def _build_students_tab(self):
        layout = QVBoxLayout(self.tab_students)
        form = QHBoxLayout()

        self.input_roll = QLineEdit()
        self.input_roll.setPlaceholderText("Roll (e.g. 2203178)")
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Name (e.g. Talha)")
        self.input_dept = QLineEdit("CSE")

        btn_add = QPushButton("Add Student")
        btn_add.clicked.connect(self._handle_add_student)

        form.addWidget(self.input_roll)
        form.addWidget(self.input_name)
        form.addWidget(self.input_dept)
        form.addWidget(btn_add)
        layout.addLayout(form)

        self.table_students = self._create_table(["ID", "Roll", "Name", "Department"])
        layout.addWidget(self.table_students)

    def _build_courses_tab(self):
        layout = QVBoxLayout(self.tab_courses)
        form = QHBoxLayout()

        self.input_course_code = QLineEdit()
        self.input_course_code.setPlaceholderText("Code (e.g. CSE 3206)")
        self.input_course_title = QLineEdit()
        self.input_course_title.setPlaceholderText("Title (e.g. SE Sessional)")
        self.input_course_credit = QLineEdit("3.0")

        btn_add = QPushButton("Add Course")
        btn_add.clicked.connect(self._handle_add_course)

        form.addWidget(self.input_course_code)
        form.addWidget(self.input_course_title)
        form.addWidget(self.input_course_credit)
        form.addWidget(btn_add)
        layout.addLayout(form)

        self.table_courses = self._create_table(["ID", "Code", "Title", "Credit"])
        layout.addWidget(self.table_courses)

    def _build_marks_tab(self):
        layout = QVBoxLayout(self.tab_marks)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Student:"))
        self.combo_student_marks = QComboBox()
        self.combo_student_marks.currentIndexChanged.connect(self._refresh_marks_table)
        row1.addWidget(self.combo_student_marks)

        row1.addWidget(QLabel("Course:"))
        self.combo_course = QComboBox()
        self.combo_course.setEditable(True)
        row1.addWidget(self.combo_course)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.input_marks = QLineEdit()
        self.input_marks.setPlaceholderText("Total Marks (0 - 100)")
        row2.addWidget(self.input_marks)

        row2.addWidget(QLabel("Strategy:"))
        self.combo_strategy_marks = self._create_strategy_combo()
        row2.addWidget(self.combo_strategy_marks)

        btn_save = QPushButton("Save Mark & Evaluate")
        btn_save.clicked.connect(self._handle_save_mark)
        row2.addWidget(btn_save)
        layout.addLayout(row2)

        self.table_marks = self._create_table(["Course", "Marks", "Grade", "Grade Point"])
        layout.addWidget(self.table_marks)

    def _build_gpa_tab(self):
        layout = QVBoxLayout(self.tab_gpa)

        top = QHBoxLayout()
        top.addWidget(QLabel("Student:"))
        self.combo_student_gpa = QComboBox()
        self.combo_student_gpa.currentIndexChanged.connect(self._refresh_gpa_view)
        top.addWidget(self.combo_student_gpa)

        top.addWidget(QLabel("Strategy:"))
        self.combo_strategy_gpa = self._create_strategy_combo()
        top.addWidget(self.combo_strategy_gpa)

        btn_recalc = QPushButton("Recalculate Grades")
        btn_recalc.clicked.connect(self._handle_recalculate)
        top.addWidget(btn_recalc)

        btn_refresh = QPushButton("Refresh Stats")
        btn_refresh.clicked.connect(self._refresh_gpa_view)
        top.addWidget(btn_refresh)
        layout.addLayout(top)

        self.txt_gpa_stats = QTextEdit()
        self.txt_gpa_stats.setReadOnly(True)
        layout.addWidget(self.txt_gpa_stats)

    def _build_transcripts_tab(self):
        layout = QVBoxLayout(self.tab_transcripts)

        top = QHBoxLayout()
        top.addWidget(QLabel("Student:"))
        self.combo_student_report = QComboBox()
        top.addWidget(self.combo_student_report)

        top.addWidget(QLabel("Format:"))
        self.combo_format = QComboBox()
        self.combo_format.addItem("Full Transcript", "transcript")
        self.combo_format.addItem("Detailed Table", "detailed")
        self.combo_format.addItem("Simple One-Liner", "simple")
        top.addWidget(self.combo_format)

        btn_gen = QPushButton("Generate")
        btn_gen.clicked.connect(self._handle_generate_report)
        top.addWidget(btn_gen)

        btn_export = QPushButton("Export .txt")
        btn_export.clicked.connect(self._handle_export_transcript)
        top.addWidget(btn_export)
        layout.addLayout(top)

        self.txt_output = QTextEdit()
        self.txt_output.setReadOnly(True)
        layout.addWidget(self.txt_output)

    def _create_table(self, headers):
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        return table

    def _create_strategy_combo(self):
        combo = QComboBox()
        combo.addItem("RUET Standard Scale", "ruet")
        combo.addItem("Curved Lenient Scale (+5 Bonus)", "curved")
        return combo

    def _strategy_from_combo(self, combo):
        return RUETGradingStrategy() if combo.currentData() == "ruet" else CurvedGradingStrategy()

    def _populate_student_combos(self):
        students = self.student_mgr.get_students()
        for combo in (self.combo_student_marks, self.combo_student_gpa, self.combo_student_report):
            current_id = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            for s in students:
                combo.addItem(f"{s['roll']} - {s['name']}", s["id"])
            if current_id is not None:
                idx = combo.findData(current_id)
                if idx >= 0:
                    combo.setCurrentIndex(idx)
            combo.blockSignals(False)

    def _refresh_students_table(self):
        students = self.student_mgr.get_students()
        self.table_students.setRowCount(len(students))
        for r, s in enumerate(students):
            self.table_students.setItem(r, 0, QTableWidgetItem(str(s["id"])))
            self.table_students.setItem(r, 1, QTableWidgetItem(s["roll"]))
            self.table_students.setItem(r, 2, QTableWidgetItem(s["name"]))
            self.table_students.setItem(r, 3, QTableWidgetItem(s["dept"]))

    def _refresh_courses_table(self):
        courses = self.course_mgr.get_courses()
        self.table_courses.setRowCount(len(courses))
        self.combo_course.clear()
        for r, c in enumerate(courses):
            self.table_courses.setItem(r, 0, QTableWidgetItem(str(c["id"])))
            self.table_courses.setItem(r, 1, QTableWidgetItem(c["code"]))
            self.table_courses.setItem(r, 2, QTableWidgetItem(c["title"]))
            self.table_courses.setItem(r, 3, QTableWidgetItem(f"{c['credit']:.1f}"))
            self.combo_course.addItem(c["code"])

    def _refresh_marks_table(self):
        student_id = self.combo_student_marks.currentData()
        if not student_id:
            self.table_marks.setRowCount(0)
            return
        grades = self.calc.get_student_grades(student_id)
        self.table_marks.setRowCount(len(grades))
        for r, g in enumerate(grades):
            self.table_marks.setItem(r, 0, QTableWidgetItem(g["course_code"]))
            self.table_marks.setItem(r, 1, QTableWidgetItem(f"{g['total_marks']:.1f}"))
            self.table_marks.setItem(r, 2, QTableWidgetItem(g["grade"]))
            self.table_marks.setItem(r, 3, QTableWidgetItem(f"{g['grade_point']:.2f}"))

    def _refresh_gpa_view(self):
        student_id = self.combo_student_gpa.currentData()
        sgpa = self.gpa_calc.calculate_gpa(student_id) if student_id else 0.0
        stats = self.gpa_calc.get_batch_stats()
        lines = [
            f"Selected Student SGPA : {sgpa:.2f}",
            "-" * 40,
            f"Total Students        : {stats['count']}",
            f"Average Batch GPA     : {stats['avg_gpa']:.2f}",
            f"Highest Batch GPA     : {stats['max_gpa']:.2f}",
            f"Passed (>= 2.00)      : {stats['passed']}",
            f"Probation / Failed    : {stats['failed']}",
        ]
        self.txt_gpa_stats.setText("\n".join(lines))

    def _refresh_all(self):
        self._refresh_students_table()
        self._refresh_courses_table()
        self._populate_student_combos()
        self._refresh_marks_table()
        self._refresh_gpa_view()

    def _on_tab_changed(self, idx):
        if idx == 0:
            self._refresh_students_table()
        elif idx == 1:
            self._refresh_courses_table()
        elif idx == 2:
            self._populate_student_combos()
            self._refresh_courses_table()
            self._refresh_marks_table()
        elif idx == 3:
            self._populate_student_combos()
            self._refresh_gpa_view()
        elif idx == 4:
            self._populate_student_combos()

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
            self._refresh_students_table()
            self._populate_student_combos()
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
            self._refresh_courses_table()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_save_mark(self):
        student_id = self.combo_student_marks.currentData()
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
            strategy = self._strategy_from_combo(self.combo_strategy_marks)
            self.calc.record_marks(student_id, course_code, marks, strategy=strategy)
            grade, gp = strategy.evaluate(marks)

            QMessageBox.information(
                self,
                "Marks Recorded",
                f"Course: {course_code}\nMarks: {marks}\nGrade: {grade} (GP: {gp:.2f})"
            )
            self.input_marks.clear()
            self._refresh_marks_table()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def _handle_recalculate(self):
        student_id = self.combo_student_gpa.currentData()
        if not student_id:
            QMessageBox.warning(self, "Error", "Please select a student first.")
            return

        strategy = self._strategy_from_combo(self.combo_strategy_gpa)
        updated = self.gpa_calc.recalculate_student_grades(student_id, strategy)
        QMessageBox.information(self, "Recalculated", f"Updated {updated} grade record(s).")
        self._refresh_gpa_view()
        self._refresh_marks_table()

    def _handle_generate_report(self):
        student_id = self.combo_student_report.currentData()
        if not student_id:
            return

        grades = self.calc.get_student_grades(student_id)
        if not grades:
            self.txt_output.setText("No marks recorded yet for this student.")
            return

        fmt = self.combo_format.currentData()
        output_text = self.transcript_svc.generate_transcript(student_id, fmt)
        self.txt_output.setText(output_text)

    def _handle_export_transcript(self):
        student_id = self.combo_student_report.currentData()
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
