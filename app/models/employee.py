from datetime import date
from typing import List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    position: Mapped[str] = mapped_column(String(60), nullable=False)
    specialization: Mapped[str | None] = mapped_column(String(80))
    hire_date: Mapped[date | None]
    base_salary: Mapped[float] = mapped_column(default=0)

    appointments: Mapped[List["Appointment"]] = relationship(back_populates="employee")
    medical_records: Mapped[List["MedicalRecord"]] = relationship(back_populates="employee")
    payrolls: Mapped[List["Payroll"]] = relationship(back_populates="employee")

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, full_name={self.full_name!r})>"
