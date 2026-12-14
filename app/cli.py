import sqlite3

from pydantic import ValidationError

from app.database import initialize_database, insert_student
from app.schemas import StudentCreate


def main() -> None:
    initialize_database()

    while True:
        print("\n1. Add student")
        print("2. View students (not implemented yet)")
        print("3. Edit student (not implemented yet)")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student_from_input()
        elif choice in ("2", "3"):
            print("This option is not implemented yet.")
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")


def add_student_from_input() -> None:
    try:
        student = StudentCreate(
            roll_number=int(input("Enter roll number: ")),
            name=input("Enter name: "),
            **{"class": input("Enter class: ")},
        )
    except (ValueError, ValidationError) as exc:
        print(f"Invalid student details: {exc}")
        return

    try:
        insert_student(
            roll_number=student.roll_number,
            name=student.name,
            class_name=student.student_class,
        )
    except sqlite3.IntegrityError:
        print(f"Roll number {student.roll_number} already exists.")
        return

    print("Student added successfully!")


if __name__ == "__main__":
    main()
