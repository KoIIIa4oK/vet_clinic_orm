from datetime import date
from typing import List

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Pet(Base):
    __tablename__ = "pets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    species: Mapped[str] = mapped_column(String(40), nullable=False)
    breed: Mapped[str | None] = mapped_column(String(60))
    birth_date: Mapped[date | None]

    owner_id: Mapped[int] = mapped_column(ForeignKey("owners.id"))

    owner: Mapped["Owner"] = relationship(back_populates="pets")
    appointments: Mapped[List["Appointment"]] = relationship(back_populates="pet")
    medical_records: Mapped[List["MedicalRecord"]] = relationship(back_populates="pet")

    def __repr__(self) -> str:
        return f"<Pet(id={self.id}, name={self.name!r}, species={self.species!r})>"
