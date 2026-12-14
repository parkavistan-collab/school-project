from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudentCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    roll_number: int = Field(gt=0)
    name: str = Field(min_length=1)
    student_class: str = Field(alias="class", min_length=1)

    @field_validator("name", "student_class")
    @classmethod
    def require_nonblank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank")
        return value


class StudentUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(min_length=1)
    student_class: str = Field(alias="class", min_length=1)

    @field_validator("name", "student_class")
    @classmethod
    def require_nonblank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank")
        return value


class StudentResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    roll_number: int
    name: str
    student_class: str = Field(alias="class")
