from datetime import date

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


def validate_visit_date(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("Дата приёма не может быть в будущем")
    return value


class MedicalRecordCreate(BaseModel):
    pet_id: int = Field(gt=0, examples=[1])
    employee_id: int = Field(gt=0, examples=[1])
    appointment_id: int | None = Field(default=None, gt=0, examples=[1])
    visit_date: date | None = Field(default=None, examples=["2026-12-28"])
    diagnosis: str | None = Field(
        default=None, max_length=300, examples=["Отит наружного уха"]
    )
    treatment: str | None = Field(
        default=None,
        max_length=500,
        examples=["Обработка ушного канала, капли 2 раза в день 7 дней"],
    )
    notes: str | None = Field(
        default=None, max_length=500, examples=["Повторный осмотр через 7 дней"]
    )

    @field_validator("visit_date")
    @classmethod
    def check_visit_date(cls, value: date | None) -> date | None:
        return validate_visit_date(value)


class MedicalRecordUpdate(BaseModel):
    visit_date: date | None = None
    diagnosis: str | None = Field(default=None, max_length=300)
    treatment: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("visit_date")
    @classmethod
    def check_visit_date(cls, value: date | None) -> date | None:
        return validate_visit_date(value)


class MedicalRecordRead(ORMModel):
    id: int
    pet_id: int
    employee_id: int
    appointment_id: int | None
    visit_date: date
    diagnosis: str | None
    treatment: str | None
    notes: str | None
