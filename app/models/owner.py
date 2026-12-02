from typing import List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Owner(Base):
    __tablename__ = "owners"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    address: Mapped[str | None] = mapped_column(String(200))

    pets: Mapped[List["Pet"]] = relationship(back_populates="owner")

    def __repr__(self) -> str:
        return f"<Owner(id={self.id}, full_name={self.full_name!r})>"
