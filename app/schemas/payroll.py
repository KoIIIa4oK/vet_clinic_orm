from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel

PERIOD_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


class PayrollCreate(BaseModel):
    employee_id: int = Field(gt=0, examples=[1])
    period: str = Field(
        pattern=PERIOD_PATTERN,
        examples=["2026-12"],
        description="Расчётный период в формате ГГГГ-ММ",
    )
    base_salary: float | None = Field(
        default=None,
        ge=0,
        examples=[60000],
        description="Если не указано, берётся оклад сотрудника",
    )
    bonus: float = Field(default=0, ge=0, examples=[5000])
    deduction: float = Field(default=0, ge=0, examples=[1000])


class PayrollUpdate(BaseModel):
    base_salary: float | None = Field(default=None, ge=0)
    bonus: float | None = Field(default=None, ge=0)
    deduction: float | None = Field(default=None, ge=0)


class PayrollRead(ORMModel):
    id: int
    employee_id: int
    period: str
    base_salary: float
    bonus: float
    deduction: float
    total: float
    paid_at: datetime | None
