# EduGrade (CLI Prototype - Work in Progress)

- **Student:** Talha (Roll: 2203178)
- **GitHub:** [Talha2203178](https://github.com/Talha2203178)
- **Email:** 2203178@ruet.ac.bd
- **Course:** CSE 3206 (Software Engineering Sessional - 22 Series)
- **Tool / Technique:** `pytest` (Self-directed learning)

---

## 📌 Project Status
This is a barebones, early prototype of an offline academic grading system.
- **Current Modules Implemented (2 Modules):**
  1. `student_manager.py`: Adds and retrieves student records from local SQLite.
  2. `grade_calculator.py`: Evaluates total marks into letter grades and grade points using grading strategies.
- **UI:** No frontend/GUI is built yet (CLI console only).
- **Postponed Modules / TODO:**
  - Module 3: Course catalog and credit weighting
  - Module 4: Multi-semester CGPA engine
  - Module 5: Desktop GUI / Web interface

---

## 🏃 How to Run the Code
```bash
# Activate python environment
source .venv/bin/activate

# Run the console demo
python main.py
```

## 🧪 How to Run Pytest
```bash
pytest
```
*Runs all 6 unit tests with code coverage summary.*

---

## 📐 Design Patterns Implemented (3 Patterns)

1. **Singleton Pattern (Creational) - `edugrade/db.py`:**
   - Ensures only one connection instance to `edugrade.db` is shared.
   - *Alternative rejected:* Opening a new `sqlite3.connect()` on every function call.

2. **Strategy Pattern (Behavioral) - `edugrade/grade_calculator.py`:**
   - Encapsulates grading policies (`RUETGradingStrategy` vs `CurvedGradingStrategy`). We can switch grading scales dynamically without altering mark storage logic.
   - *Alternative rejected:* Massive hardcoded `if-elif-else` checks directly inside calculation functions.

3. **Factory Pattern (Creational) - `edugrade/grade_calculator.py`:**
   - `GradeReportFactory.format_report()` creates either a simple summary string or a detailed grade table.
   - *Alternative rejected:* Monolithic string format function with scattered condition checks.

---

## 🔬 Self-Directed Learning: Pytest
Instead of Python's standard `unittest`, I used **`pytest`**:
- Simpler `assert` syntax without needing `self.assertEqual()`.
- Fixture support (`@pytest.fixture`) for temporary test databases.
- Isolated database dependency in `test_grade_calculator_with_mock()` using `unittest.mock.MagicMock`.

---

## 🌿 Git Branches & Merge Conflict
- **Branches:** `main`, `feature/database`, `feature/grading-strategy`, `feature/curved-scale-conflict`
- **Conflict:** A conflict was generated on the curved bonus logic between `feature/grading-strategy` and `feature/curved-scale-conflict`, resolved manually, and merged into `main`.
