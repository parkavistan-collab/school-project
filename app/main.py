from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from app.database import initialize_database
from app.routers.students import router as students_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(title="Student Management System", lifespan=lifespan)
app.include_router(students_router, prefix="/students", tags=["Students"])
