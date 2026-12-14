import sqlite3

from fastapi import APIRouter, HTTPException, Path, status

from app.database import (
    delete_student,
    fetch_students,
    insert_student,
    update_student,
)
from app.schemas import StudentCreate, StudentResponse, StudentUpdate

router = APIRouter()


@router.get("", response_model=list[StudentResponse])
def list_students() -> list[StudentResponse]:
    return [
        StudentResponse(
            roll_number=roll_number,
            name=name,
            student_class=class_name,
        )
        for roll_number, name, class_name in fetch_students()
    ]


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_student(student: StudentCreate) -> StudentResponse:
    try:
        insert_student(
            roll_number=student.roll_number,
            name=student.name,
            class_name=student.student_class,
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Roll number {student.roll_number} already exists",
        ) from exc

    return StudentResponse(
        roll_number=student.roll_number,
        name=student.name,
        student_class=student.student_class,
    )


@router.put("/{roll_number}", response_model=StudentResponse)
def edit_student(roll_number: int, student: StudentUpdate) -> StudentResponse:
    if roll_number <= 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Roll number must be a positive integer",
        )

    if not update_student(
        roll_number=roll_number,
        name=student.name,
        class_name=student.student_class,
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with roll number {roll_number} not found",
        )

    return StudentResponse(
        roll_number=roll_number,
        name=student.name,
        student_class=student.student_class,
    )


@router.delete(
    "/{roll_number}",
    response_model=StudentResponse,
)
def remove_student(roll_number: int = Path(gt=0)) -> StudentResponse:
    deleted_student = delete_student(roll_number)
    if deleted_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with roll number {roll_number} not found",
        )

    deleted_roll_number, name, class_name = deleted_student
    return StudentResponse(
        roll_number=deleted_roll_number,
        name=name,
        student_class=class_name,
    )
