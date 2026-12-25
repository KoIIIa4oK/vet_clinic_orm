from datetime import date

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


def validate_hire_date(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("Дата приёма на работу не может быть в будущем")
    return value


class EmployeeBase(BaseModel):
    full_name: str = Field(
        min_length=1, max_length=120, examples=["Петров Иван Сергеевич"]
    )
    position: str = Field(min_length=1, max_length=60, examples=["врач"])
    specialization: str | None = Field(
        default=None, max_length=80, examples=["терапевт"]
    )
    hire_date: date | None = Field(default=None, examples=["2023-02-01"])
    base_salary: float = Field(default=0, ge=0, examples=[60000])

    @field_validator("full_name", "position")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("specialization")
    @classmethod
    def strip_specialization(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("hire_date")
    @classmethod
    def check_hire_date(cls, value: date | None) -> date | None:
        return validate_hire_date(value)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    position: str | None = Field(default=None, min_length=1, max_length=60)
    specialization: str | None = Field(default=None, max_length=80)
    hire_date: date | None = None
    base_salary: float | None = Field(default=None, ge=0)

    @field_validator("full_name", "position")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("specialization")
    @classmethod
    def strip_specialization(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("hire_date")
    @classmethod
    def check_hire_date(cls, value: date | None) -> date | None:
        return validate_hire_date(value)


class EmployeeRead(ORMModel):
    id: int
    full_name: str
    position: str
    specialization: str | None
    hire_date: date | None
    base_salary: float
