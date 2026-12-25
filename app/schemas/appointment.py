from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel

AppointmentStatus = Literal["запланирован", "подтверждён", "завершён", "отменён"]


def validate_naive_datetime(value: datetime | None) -> datetime | None:
    """Не принимает время с часовым поясом, чтобы не смешивать его с локальным."""
    if value is not None and value.tzinfo is not None:
        raise ValueError(
            "Укажите дату и время без часового пояса, "
            "например 2026-12-26T10:00:00"
        )
    return value


class AppointmentCreate(BaseModel):
    pet_id: int = Field(gt=0, examples=[1])
    employee_id: int = Field(gt=0, examples=[1])
    scheduled_at: datetime = Field(examples=["2026-12-26T10:00:00"])
    comment: str | None = Field(
        default=None, max_length=300, examples=["Первичный осмотр"]
    )

    @field_validator("scheduled_at")
    @classmethod
    def check_scheduled_at(cls, value: datetime) -> datetime:
        return validate_naive_datetime(value)

    @field_validator("comment")
    @classmethod
    def strip_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class AppointmentUpdate(BaseModel):
    pet_id: int | None = Field(default=None, gt=0)
    employee_id: int | None = Field(default=None, gt=0)
    scheduled_at: datetime | None = None
    comment: str | None = Field(default=None, max_length=300)

    @field_validator("scheduled_at")
    @classmethod
    def check_scheduled_at(cls, value: datetime | None) -> datetime | None:
        return validate_naive_datetime(value)

    @field_validator("comment")
    @classmethod
    def strip_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus = Field(examples=["подтверждён"])


class AppointmentRead(ORMModel):
    id: int
    pet_id: int
    employee_id: int
    scheduled_at: datetime
    status: str
    comment: str | None
