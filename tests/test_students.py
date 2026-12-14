import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import database
from app.main import app


class AddStudentEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "students.db"
        self.database_path_patch = patch.object(
            database, "DATABASE_PATH", self.database_path
        )
        self.database_path_patch.start()
        self.client_context = TestClient(app)
        self.client = self.client_context.__enter__()

    def tearDown(self) -> None:
        self.client_context.__exit__(None, None, None)
        self.database_path_patch.stop()
        self.temporary_directory.cleanup()

    def test_add_student_returns_created_student(self) -> None:
        response = self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.json(),
            {"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

    def test_list_students_returns_students_ordered_by_roll_number(self) -> None:
        self.client.post(
            "/students",
            json={"roll_number": 102, "name": "Bala", "class": "10-B"},
        )
        self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

        response = self.client.get("/students")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            [
                {"roll_number": 101, "name": "Arun", "class": "10-A"},
                {"roll_number": 102, "name": "Bala", "class": "10-B"},
            ],
        )

    def test_list_students_returns_empty_list_when_no_students_exist(self) -> None:
        response = self.client.get("/students")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_edit_student_updates_name_and_class(self) -> None:
        self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

        response = self.client.put(
            "/students/101",
            json={"name": "Arun Kumar", "class": "10-B"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"roll_number": 101, "name": "Arun Kumar", "class": "10-B"},
        )
        self.assertEqual(
            self.client.get("/students").json(),
            [{"roll_number": 101, "name": "Arun Kumar", "class": "10-B"}],
        )

    def test_edit_student_returns_not_found_for_unknown_roll_number(self) -> None:
        response = self.client.put(
            "/students/999",
            json={"name": "Arun", "class": "10-A"},
        )

        self.assertEqual(response.status_code, 404)

    def test_edit_student_rejects_blank_details(self) -> None:
        self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

        response = self.client.put(
            "/students/101",
            json={"name": "  ", "class": "10-B"},
        )

        self.assertEqual(response.status_code, 422)

    def test_delete_student_removes_student(self) -> None:
        self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Arun", "class": "10-A"},
        )

        response = self.client.delete("/students/101")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"roll_number": 101, "name": "Arun", "class": "10-A"},
        )
        self.assertEqual(self.client.get("/students").json(), [])

    def test_delete_student_returns_not_found_for_unknown_roll_number(self) -> None:
        response = self.client.delete("/students/999")

        self.assertEqual(response.status_code, 404)

    def test_delete_student_rejects_nonpositive_roll_number(self) -> None:
        response = self.client.delete("/students/0")

        self.assertEqual(response.status_code, 422)

    def test_duplicate_roll_number_returns_conflict(self) -> None:
        student = {"roll_number": 101, "name": "Arun", "class": "10-A"}
        self.client.post("/students", json=student)

        response = self.client.post(
            "/students",
            json={"roll_number": 101, "name": "Kavi", "class": "10-B"},
        )

        self.assertEqual(response.status_code, 409)

    def test_invalid_student_details_are_rejected(self) -> None:
        response = self.client.post(
            "/students",
            json={"roll_number": 0, "name": "  ", "class": "10-A"},
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
