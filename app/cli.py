import sqlite3

from pydantic import ValidationError

from app.database import (
    fetch_students,
    delete_student,
    initialize_database,
    insert_student,
    update_student,
)
from app.schemas import StudentCreate, StudentUpdate


def main() -> None:
    initialize_database()

    while True:
        print("\n1. Add student")
        print("2. View students")
        print("3. Edit student")
        print("4. Delete student")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student_from_input()
        elif choice == "2":
            view_students()
        elif choice == "3":
            edit_student_from_input()
        elif choice == "4":
            delete_student_from_input()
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


def view_students() -> None:
    students = fetch_students()
    if not students:
        print("No students found.")
        return

    print("\nRoll Number | Name | Class")
    print("-" * 31)
    for roll_number, name, class_name in students:
        print(f"{roll_number} | {name} | {class_name}")


def edit_student_from_input() -> None:
    try:
        roll_number = int(input("Enter roll number to edit: "))
        student = StudentUpdate(
            name=input("Enter new name: "),
            **{"class": input("Enter new class: ")},
        )
    except (ValueError, ValidationError) as exc:
        print(f"Invalid student details: {exc}")
        return

    if roll_number <= 0:
        print("Invalid student details: roll number must be a positive integer.")
        return

    if not update_student(
        roll_number=roll_number,
        name=student.name,
        class_name=student.student_class,
    ):
        print(f"Student with roll number {roll_number} not found.")
        return

    print("Student updated successfully!")


def delete_student_from_input() -> None:
    try:
        roll_number = int(input("Enter roll number to delete: "))
    except ValueError as exc:
        print(f"Invalid roll number: {exc}")
        return

    if roll_number <= 0:
        print("Invalid roll number: must be a positive integer.")
        return

    deleted_student = delete_student(roll_number)
    if deleted_student is None:
        print(f"Student with roll number {roll_number} not found.")
        return

    deleted_roll_number, name, class_name = deleted_student
    print(
        "Student deleted successfully: "
        f"{deleted_roll_number} | {name} | {class_name}"
    )


if __name__ == "__main__":
    main()
