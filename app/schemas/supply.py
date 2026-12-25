from datetime import datetime

from pydantic import BaseModel, Field, computed_field, field_validator

from app.schemas.common import ORMModel


class SupplyBase(BaseModel):
    name: str = Field(min_length=1, max_length=120, examples=["Вакцина Nobivac"])
    unit: str = Field(default="шт", min_length=1, max_length=20, examples=["доза"])
    quantity: float = Field(default=0, ge=0, examples=[10])
    min_quantity: float = Field(default=0, ge=0, examples=[5])
    price: float = Field(default=0, ge=0, examples=[450])

    @field_validator("name", "unit")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class SupplyCreate(SupplyBase):
    pass


class SupplyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    unit: str | None = Field(default=None, min_length=1, max_length=20)
    min_quantity: float | None = Field(default=None, ge=0)
    price: float | None = Field(default=None, ge=0)

    @field_validator("name", "unit")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class SupplyMovementCreate(BaseModel):
    quantity: float = Field(gt=0, examples=[20])
    comment: str | None = Field(
        default=None, max_length=300, examples=["Поставка от ветеринарного склада"]
    )

    @field_validator("comment")
    @classmethod
    def strip_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class SupplyRead(ORMModel):
    id: int
    name: str
    unit: str
    quantity: float
    min_quantity: float
    price: float

    @computed_field(return_type=bool)
    @property
    def is_low_stock(self) -> bool:
        return self.quantity <= self.min_quantity


class SupplyMovementRead(ORMModel):
    id: int
    supply_id: int
    movement_type: str
    quantity: float
    moved_at: datetime
    comment: str | None
