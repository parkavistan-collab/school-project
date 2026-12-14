# Student Management System

This project currently implements the **add** and **view students** operations
using FastAPI and SQLite. A student's roll number is unique.

## Project structure

```text
app/
  database.py          SQLite setup and student queries
  cli.py               Terminal menu (add and view students)
  main.py              FastAPI application
  routers/
    students.py        Add-student endpoint
  schemas.py           Request and response validation
data/                  Created automatically for the SQLite database
tests/
  test_students.py     Endpoint tests
  test_cli.py          Terminal menu tests
```

## Run the API

```bash
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the endpoint in Swagger UI.

For the terminal menu, run:

```bash
python -m app.cli
```

Choose `1` to add a student or `2` to view all saved students. The edit option
is shown in the menu but is not implemented yet.

## View students

`GET /students`

Returns all saved students ordered by roll number. If there are no students,
the response is an empty JSON array (`[]`). The terminal menu displays
`No students found.` in that case.

## Add a student

`POST /students`

Request body:

```json
{
  "roll_number": 101,
  "name": "Arun",
  "class": "10-A"
}
```

On success, the API returns `201 Created`:

```json
{
  "roll_number": 101,
  "name": "Arun",
  "class": "10-A"
}
```

Roll numbers must be positive integers, and duplicate roll numbers return
`409 Conflict`. Blank names or classes are rejected with `422 Unprocessable
Entity`.

Run the tests with:

```bash
python -m unittest discover -s tests
```