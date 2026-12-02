from datetime import datetime
from typing import List

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id"))
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    scheduled_at: Mapped[datetime]
    status: Mapped[str] = mapped_column(String(30), default="запланирован")
    comment: Mapped[str | None] = mapped_column(String(300))

    pet: Mapped["Pet"] = relationship(back_populates="appointments")
    employee: Mapped["Employee"] = relationship(back_populates="appointments")
    medical_records: Mapped[List["MedicalRecord"]] = relationship(
        back_populates="appointment"
    )

    def __repr__(self) -> str:
        return f"<Appointment(id={self.id}, scheduled_at={self.scheduled_at})>"
