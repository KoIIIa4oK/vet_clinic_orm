import re

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


def normalize_phone(value: str) -> str:
    """Убирает пробелы, дефисы и скобки, оставляя цифры и ведущий «+»."""
    value = value.strip()
    normalized = re.sub(r"[\s\-()]", "", value)
    if not re.fullmatch(r"\+?[0-9]{5,20}", normalized):
        raise ValueError(
            "Телефон должен содержать от 5 до 20 цифр; допускается ведущий знак «+»"
        )
    return normalized


class OwnerBase(BaseModel):
    full_name: str = Field(
        min_length=1,
        max_length=120,
        examples=["Иванова Анна Сергеевна"],
        description="ФИО владельца питомца",
    )
    phone: str = Field(
        min_length=5,
        max_length=25,
        examples=["+7 (900) 111-22-33"],
        description="Контактный телефон; пробелы, дефисы и скобки удаляются при сохранении",
    )
    address: str | None = Field(
        default=None,
        max_length=200,
        examples=["г. Владимир, ул. Мира, д. 5, кв. 12"],
    )

    @field_validator("full_name")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("phone")
    @classmethod
    def normalize_phone_value(cls, value: str) -> str:
        return normalize_phone(value)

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
    phone: str | None = Field(default=None, min_length=5, max_length=25)
    address: str | None = Field(default=None, max_length=200)

    @field_validator("full_name")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("phone")
    @classmethod
    def normalize_optional_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_phone(value)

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
