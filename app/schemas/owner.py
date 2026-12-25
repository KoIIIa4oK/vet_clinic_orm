from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel

PHONE_PATTERN = r"^\+?[0-9\-\s()]{5,20}$"


class OwnerBase(BaseModel):
    full_name: str = Field(
        min_length=1,
        max_length=120,
        examples=["Иванова Анна Сергеевна"],
        description="ФИО владельца питомца",
    )
    phone: str = Field(
        min_length=5,
        max_length=20,
        pattern=PHONE_PATTERN,
        examples=["+7-900-111-22-33"],
        description="Контактный телефон",
    )
    address: str | None = Field(
        default=None,
        max_length=200,
        examples=["г. Владимир, ул. Мира, д. 5, кв. 12"],
    )

    @field_validator("full_name", "phone")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("address")
    @classmethod
    def strip_address(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class OwnerCreate(OwnerBase):
    pass


class OwnerUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    phone: str | None = Field(
        default=None, min_length=5, max_length=20, pattern=PHONE_PATTERN
    )
    address: str | None = Field(default=None, max_length=200)

    @field_validator("full_name", "phone")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("address")
    @classmethod
    def strip_address(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class OwnerRead(ORMModel):
    id: int
    full_name: str
    phone: str
    address: str | None
