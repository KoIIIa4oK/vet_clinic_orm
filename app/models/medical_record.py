from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id"))
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    appointment_id: Mapped[int | None] = mapped_column(ForeignKey("appointments.id"))
    visit_date: Mapped[date] = mapped_column(default=date.today)
    diagnosis: Mapped[str | None] = mapped_column(String(300))
    treatment: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(String(500))

    pet: Mapped["Pet"] = relationship(back_populates="medical_records")
    employee: Mapped["Employee"] = relationship(back_populates="medical_records")
    appointment: Mapped["Appointment | None"] = relationship(
        back_populates="medical_records"
    )

    def __repr__(self) -> str:
        return f"<MedicalRecord(id={self.id}, visit_date={self.visit_date})>"
