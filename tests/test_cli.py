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


if __name__ == "__main__":
    unittest.main()
