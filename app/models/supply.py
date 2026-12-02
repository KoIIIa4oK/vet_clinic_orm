from typing import List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Supply(Base):
    __tablename__ = "supplies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="шт")
    quantity: Mapped[float] = mapped_column(default=0)
    min_quantity: Mapped[float] = mapped_column(default=0)
    price: Mapped[float] = mapped_column(default=0)

    movements: Mapped[List["SupplyMovement"]] = relationship(back_populates="supply")

    def __repr__(self) -> str:
        return f"<Supply(id={self.id}, name={self.name!r}, quantity={self.quantity})>"
