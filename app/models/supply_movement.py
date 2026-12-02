from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SupplyMovement(Base):
    __tablename__ = "supply_movements"

    id: Mapped[int] = mapped_column(primary_key=True)
    supply_id: Mapped[int] = mapped_column(ForeignKey("supplies.id"))
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[float] = mapped_column(default=0)
    moved_at: Mapped[datetime] = mapped_column(default=datetime.now)
    comment: Mapped[str | None] = mapped_column(String(300))

    supply: Mapped["Supply"] = relationship(back_populates="movements")

    def __repr__(self) -> str:
        return (
            f"<SupplyMovement(id={self.id}, type={self.movement_type!r}, "
            f"quantity={self.quantity})>"
        )
