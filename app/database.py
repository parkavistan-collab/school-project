import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent.parent / "data" / "students.db"


def initialize_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                roll_number INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
            """
        )
        connection.commit()


def insert_student(roll_number: int, name: str, class_name: str) -> None:
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO students (roll_number, name, class_name)
                VALUES (?, ?, ?)
                """,
                (roll_number, name, class_name),
            )


def fetch_students() -> list[tuple[int, str, str]]:
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        rows = connection.execute(
            """
            SELECT roll_number, name, class_name
            FROM students
            ORDER BY roll_number
            """
        ).fetchall()
    return rows


def update_student(roll_number: int, name: str, class_name: str) -> bool:
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE students
                SET name = ?, class_name = ?
                WHERE roll_number = ?
                """,
                (name, class_name, roll_number),
            )
    return cursor.rowcount > 0


def delete_student(roll_number: int) -> tuple[int, str, str] | None:
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            student = connection.execute(
                """
                SELECT roll_number, name, class_name
                FROM students
                WHERE roll_number = ?
                """,
                (roll_number,),
            ).fetchone()
            if student is not None:
                connection.execute(
                    "DELETE FROM students WHERE roll_number = ?",
                    (roll_number,),
                )
    return student
