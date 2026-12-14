import sqlite3

from fastapi import APIRouter, HTTPException, status

from app.database import fetch_students, insert_student
from app.schemas import StudentCreate, StudentResponse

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
