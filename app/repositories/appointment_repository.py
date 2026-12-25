from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment, MedicalRecord


class AppointmentRepository:
    """Репозиторий записей на приём."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, appointment_id: int) -> Appointment | None:
        return self.session.get(Appointment, appointment_id)

    def get_all(
        self,
        pet_id: int | None = None,
        employee_id: int | None = None,
        status: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        stmt = select(Appointment).order_by(Appointment.scheduled_at, Appointment.id)
        if pet_id is not None:
            stmt = stmt.where(Appointment.pet_id == pet_id)
        if employee_id is not None:
            stmt = stmt.where(Appointment.employee_id == employee_id)
        if status:
            stmt = stmt.where(Appointment.status == status)
        if date_from is not None:
            stmt = stmt.where(Appointment.scheduled_at >= date_from)
        if date_to is not None:
            stmt = stmt.where(Appointment.scheduled_at <= date_to)
        return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

    def find_conflicting(
        self,
        employee_id: int,
        scheduled_at: datetime,
        window_minutes: int = 30,
        exclude_id: int | None = None,
    ) -> Appointment | None:
        """Ищет активную запись сотрудника рядом с указанным временем."""
        delta = timedelta(minutes=window_minutes)
        stmt = (
            select(Appointment)
            .where(
                Appointment.employee_id == employee_id,
                Appointment.status.notin_(["отменён", "завершён"]),
                Appointment.scheduled_at >= scheduled_at - delta,
                Appointment.scheduled_at <= scheduled_at + delta,
            )
            .limit(1)
        )
        if exclude_id is not None:
            stmt = stmt.where(Appointment.id != exclude_id)
        return self.session.scalar(stmt)

    def add(
        self,
        pet_id: int,
        employee_id: int,
        scheduled_at: datetime,
        status: str = "запланирован",
        comment: str | None = None,
    ) -> Appointment:
        appointment = Appointment(
            pet_id=pet_id,
            employee_id=employee_id,
            scheduled_at=scheduled_at,
            status=status,
            comment=comment,
        )
        self.session.add(appointment)
        self.session.commit()
        self.session.refresh(appointment)
        return appointment

    def update(self, appointment: Appointment, **fields) -> Appointment:
        for name, value in fields.items():
            if hasattr(appointment, name):
                setattr(appointment, name, value)
        self.session.commit()
        self.session.refresh(appointment)
        return appointment

    def delete(self, appointment: Appointment) -> None:
        self.session.delete(appointment)
        self.session.commit()

    def has_medical_records(self, appointment_id: int) -> bool:
        stmt = select(MedicalRecord.id).where(
            MedicalRecord.appointment_id == appointment_id
        ).limit(1)
        return self.session.scalar(stmt) is not None
