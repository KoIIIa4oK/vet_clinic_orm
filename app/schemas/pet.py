from datetime import date

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


def validate_birth_date(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("Дата рождения не может быть в будущем")
    return value


class PetBase(BaseModel):
    name: str = Field(min_length=1, max_length=60, examples=["Барсик"])
    species: str = Field(min_length=1, max_length=40, examples=["кот"])
    breed: str | None = Field(default=None, max_length=60, examples=["британец"])
    birth_date: date | None = Field(default=None, examples=["2022-05-12"])
    owner_id: int = Field(gt=0, examples=[1])

    @field_validator("name", "species")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("breed")
    @classmethod
    def strip_breed(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, value: date | None) -> date | None:
        return validate_birth_date(value)


class PetCreate(PetBase):
    pass


class PetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=60)
    species: str | None = Field(default=None, min_length=1, max_length=40)
    breed: str | None = Field(default=None, max_length=60)
    birth_date: date | None = None
    owner_id: int | None = Field(default=None, gt=0)

    @field_validator("name", "species")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value

    @field_validator("breed")
    @classmethod
    def strip_breed(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, value: date | None) -> date | None:
        return validate_birth_date(value)


class PetRead(ORMModel):
    id: int
    name: str
    species: str
    breed: str | None
    birth_date: date | None
    owner_id: int
