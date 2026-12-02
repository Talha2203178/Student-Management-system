import pytest
from unittest.mock import MagicMock
from edugrade.db import Database
from edugrade.student_manager import StudentManager
from edugrade.course_manager import CourseManager
from edugrade.grade_calculator import (
    GradeCalculator,
    RUETGradingStrategy,
    CurvedGradingStrategy,
    GradeReportFactory
)


def test_database_singleton(tmp_path):
    db_file = str(tmp_path / "singleton_test.db")
    Database._instance = None
    db1 = Database(db_file)
    db2 = Database(db_file)
    assert db1 is db2
    Database._instance = None


def test_ruet_grading_strategy():
    strat = RUETGradingStrategy()
    assert strat.evaluate(85.0) == ("A+", 4.00)
    assert strat.evaluate(77.0) == ("A", 3.75)
    assert strat.evaluate(35.0) == ("F", 0.00)


def test_curved_grading_strategy():
    strat = CurvedGradingStrategy()
    assert strat.evaluate(76.0) == ("A+", 4.00)
    assert strat.evaluate(36.0) == ("D", 2.00)


def test_grade_report_factory():
    student = {"roll": "2203178", "name": "Talha"}
    grades = [{"course_code": "CSE 3206", "total_marks": 85.0, "grade": "A+", "grade_point": 4.00}]

    detailed_report = GradeReportFactory.get_report("detailed")
    assert detailed_report.__class__.__name__ == "DetailedReport"
    detailed_text = detailed_report.format(student, grades)
    assert "CSE 3206" in detailed_text
    assert "2203178" in detailed_text

    simple_report = GradeReportFactory.get_report("simple")
    assert simple_report.__class__.__name__ == "SimpleReport"
    simple_text = simple_report.format(student, grades)
    assert "[2203178 - Talha] -> CSE 3206: A+" in simple_text

    with pytest.raises(ValueError):
        GradeReportFactory.get_report("unknown_type")


def test_student_manager(tmp_path):
    db_file = str(tmp_path / "students_test.db")
    Database._instance = None
    db = Database(db_file)
    mgr = StudentManager(db)

    sid = mgr.add_student("2203178", "Talha", "CSE")
    assert sid > 0

    student = mgr.get_student_by_roll("2203178")
    assert student is not None
    assert student["name"] == "Talha"

    with pytest.raises(ValueError):
        mgr.add_student("2203178", "Duplicate Talha")

    Database._instance = None


def test_grade_calculator_with_mock():
    mock_db = MagicMock()
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    mock_db.get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 10

    calc = GradeCalculator(db=mock_db)
    mid = calc.record_marks(student_id=1, course_code="CSE 3206", marks=85.0)

    assert mid == 10
    mock_cursor.execute.assert_called_once()
    mock_conn.commit.assert_called_once()


def test_course_manager(tmp_path):
    db_file = str(tmp_path / "courses_test.db")
    Database._instance = None
    db = Database(db_file)
    mgr = CourseManager(db)

    cid = mgr.add_course("cse 3206", "Software Engineering Sessional", 1.5)
    assert cid > 0

    course = mgr.get_course_by_code("CSE 3206")
    assert course is not None
    assert course["credit"] == 1.5
    assert len(mgr.get_courses()) == 1

    with pytest.raises(ValueError):
        mgr.add_course("CSE 3206", "Duplicate Course", 3.0)

    with pytest.raises(ValueError):
        mgr.add_course("CSE 3201", "Invalid Credit", 0)

    Database._instance = None


def test_course_manager_with_mock():
    mock_db = MagicMock()
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    mock_db.get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = None
    mock_cursor.lastrowid = 5

    mgr = CourseManager(db=mock_db)
    cid = mgr.add_course("CSE 3201", "Operating Systems", 3.0)

    assert cid == 5
    mock_cursor.execute.assert_called()
    mock_conn.commit.assert_called_once()
