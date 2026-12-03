# EduGrade — Offline Student Grading & Academic Evaluation System

- **Author:** A.T.M. Zobayerul Islam (Roll: 2203178)
- **Email:** 2203178@ruet.ac.bd
- **Course:** CSE 3206 — Software Engineering Sessional (22 Series, RUET)
- **Repository:** https://github.com/Talha2203178/Student-Management-system
- **Stack:** Python 3, PySide6 (Qt6 Desktop GUI), SQLite3
- **Self-Directed Tool:** `pytest` & `pytest-cov`

---

## Overview

**EduGrade** is an offline desktop application for university course coordinators and instructors to manage students, courses, marks evaluation, credit-weighted SGPA computation, batch analytics, and academic transcript export without internet access.

---

## Functional Modules

1. **Student Management (`edugrade/student_manager.py`):** Register students (`roll`, `name`, `dept`) with duplicate roll validation and profile lookup.
2. **Course Management (`edugrade/course_manager.py`):** Manage course offerings (`code`, `title`, `credit`) with unique course code enforcement.
3. **Marks & Evaluation (`edugrade/grade_calculator.py`):** Record student marks (`0–100`) and evaluate letter grades and grade points using interchangeable grading strategies.
4. **GPA & Batch Analytics (`edugrade/gpa_calculator.py`):** Compute credit-weighted SGPA, recalculate grades when switching grading policies, and view batch pass/fail statistics.
5. **Transcript & Export Service (`edugrade/transcript_service.py`):** Generate formatted reports (`transcript`, `detailed`, `simple`) and export transcripts to `.txt` files.

---

## Design Patterns Used

- **Singleton (Creational) — `edugrade/db.py` (`Database`):** Shares a single SQLite connection (`edugrade.db`) across all modules to prevent file-locking conflicts.
- **Strategy (Behavioral) — `edugrade/grade_calculator.py` (`GradingStrategy`):** Switches between `RUETGradingStrategy` and `CurvedGradingStrategy` (+5% bonus) at runtime without modifying calculation callers.
- **Factory Method (Creational) — `edugrade/grade_calculator.py` (`GradeReportFactory`):** Instantiates `DetailedReport`, `SimpleReport`, or `TranscriptReport` polymorphically behind the `GradeReport` interface.

---

## Setup & Usage

```bash
# 1. Create and activate virtual environment
python3 -m venv --system-site-packages .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Tabbed Desktop GUI
python3 gui.py

# 4. Run the CLI Demo
python3 main.py
```

---

## Running Tests (`pytest`)

```bash
pytest
```

Executes all **12 unit and integration tests** in `test_edugrade.py` (including `unittest.mock.MagicMock` database isolation tests) with coverage reporting (**91% total coverage**).

---

## UML Diagrams

- [`docs/uml_class_diagram.png`](docs/uml_class_diagram.png)
- [`docs/uml_use_case_diagram.png`](docs/uml_use_case_diagram.png)
