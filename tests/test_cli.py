import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from app import database
from app.cli import main


class AddStudentCliTests(unittest.TestCase):
    def test_choice_one_prompts_for_details_and_adds_student(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                inputs = iter(["1", "101", "Arun", "10-A", "0"])
                output = StringIO()
                with patch(
                    "builtins.input", side_effect=lambda _: next(inputs)
                ) as mock_input:
                    with redirect_stdout(output):
                        main()

                mock_input.assert_any_call("Enter roll number: ")
                mock_input.assert_any_call("Enter name: ")
                mock_input.assert_any_call("Enter class: ")
                self.assertIn("Student added successfully!", output.getvalue())

                with closing(sqlite3.connect(database_path)) as connection:
                    student = connection.execute(
                        "SELECT roll_number, name, class_name FROM students"
                    ).fetchone()

                self.assertEqual(student, (101, "Arun", "10-A"))

    def test_choice_two_displays_saved_student(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                database.initialize_database()
                database.insert_student(101, "Arun", "10-A")
                inputs = iter(["2", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

        self.assertIn("Roll Number | Name | Class", output.getvalue())
        self.assertIn("101 | Arun | 10-A", output.getvalue())

    def test_choice_two_shows_message_when_no_students_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                inputs = iter(["2", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

        self.assertIn("No students found.", output.getvalue())

    def test_choice_three_edits_student_details(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                database.initialize_database()
                database.insert_student(101, "Arun", "10-A")
                inputs = iter(["3", "101", "Arun Kumar", "10-B", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

                with closing(sqlite3.connect(database_path)) as connection:
                    student = connection.execute(
                        "SELECT roll_number, name, class_name FROM students"
                    ).fetchone()

        self.assertEqual(student, (101, "Arun Kumar", "10-B"))
        self.assertIn("Student updated successfully!", output.getvalue())

    def test_choice_three_reports_unknown_roll_number(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                inputs = iter(["3", "999", "Arun", "10-A", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

        self.assertIn("Student with roll number 999 not found.", output.getvalue())

    def test_choice_four_deletes_student(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                database.initialize_database()
                database.insert_student(101, "Arun", "10-A")
                inputs = iter(["4", "101", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

                self.assertEqual(database.fetch_students(), [])

        self.assertIn(
            "Student deleted successfully: 101 | Arun | 10-A",
            output.getvalue(),
        )

    def test_choice_four_reports_unknown_roll_number(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "students.db"
            with patch.object(database, "DATABASE_PATH", database_path):
                inputs = iter(["4", "999", "0"])
                output = StringIO()
                with patch("builtins.input", side_effect=lambda _: next(inputs)):
                    with redirect_stdout(output):
                        main()

        self.assertIn("Student with roll number 999 not found.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
