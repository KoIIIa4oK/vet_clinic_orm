from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel

AppointmentStatus = Literal["запланирован", "подтверждён", "завершён", "отменён"]


class AppointmentCreate(BaseModel):
    pet_id: int = Field(gt=0, examples=[1])
    employee_id: int = Field(gt=0, examples=[1])
    scheduled_at: datetime = Field(examples=["2026-12-28T10:00:00"])
    comment: str | None = Field(
        default=None, max_length=300, examples=["Первичный осмотр"]
    )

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
