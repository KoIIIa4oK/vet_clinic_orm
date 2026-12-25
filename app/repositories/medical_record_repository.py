from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MedicalRecord


class MedicalRecordRepository:
    """Репозиторий записей в медицинских картах."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, record_id: int) -> MedicalRecord | None:
        return self.session.get(MedicalRecord, record_id)

    def get_all(
        self,
        pet_id: int | None = None,
        employee_id: int | None = None,
        appointment_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[MedicalRecord]:
        stmt = select(MedicalRecord).order_by(
            MedicalRecord.visit_date.desc(), MedicalRecord.id.desc()
        )
        if pet_id is not None:
            stmt = stmt.where(MedicalRecord.pet_id == pet_id)
        if employee_id is not None:
            stmt = stmt.where(MedicalRecord.employee_id == employee_id)
        if appointment_id is not None:
            stmt = stmt.where(MedicalRecord.appointment_id == appointment_id)
        return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

    def get_by_appointment(self, appointment_id: int) -> MedicalRecord | None:
        stmt = select(MedicalRecord).where(
            MedicalRecord.appointment_id == appointment_id
        )
        return self.session.scalar(stmt)

    def add(
        self,
        pet_id: int,
        employee_id: int,
        appointment_id: int | None = None,
        visit_date: date | None = None,
        diagnosis: str | None = None,
        treatment: str | None = None,
        notes: str | None = None,
    ) -> MedicalRecord:
        record = MedicalRecord(
            pet_id=pet_id,
            employee_id=employee_id,
            appointment_id=appointment_id,
            visit_date=visit_date or date.today(),
            diagnosis=diagnosis,
            treatment=treatment,
            notes=notes,
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def update(self, record: MedicalRecord, **fields) -> MedicalRecord:
        for name, value in fields.items():
            if hasattr(record, name):
                setattr(record, name, value)
        self.session.commit()
        self.session.refresh(record)
        return record

    def delete(self, record: MedicalRecord) -> None:
        self.session.delete(record)
        self.session.commit()
