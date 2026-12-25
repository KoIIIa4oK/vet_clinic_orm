from datetime import date

from sqlalchemy.orm import Session

from app.models import MedicalRecord
from app.repositories import (
    AppointmentRepository,
    EmployeeRepository,
    MedicalRecordRepository,
    PetRepository,
)
from app.schemas.medical_record import MedicalRecordCreate, MedicalRecordUpdate
from app.services.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)


class MedicalRecordService:
    """Бизнес-логика ведения медицинских карт."""

    def __init__(self, session: Session):
        self.session = session
        self.records = MedicalRecordRepository(session)
        self.pets = PetRepository(session)
        self.employees = EmployeeRepository(session)
        self.appointments = AppointmentRepository(session)

    def list_records(
        self,
        pet_id: int | None = None,
        employee_id: int | None = None,
        appointment_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[MedicalRecord]:
        return self.records.get_all(
            pet_id=pet_id,
            employee_id=employee_id,
            appointment_id=appointment_id,
            skip=skip,
            limit=limit,
        )

    def get_record(self, record_id: int) -> MedicalRecord:
        record = self.records.get_by_id(record_id)
        if record is None:
            raise NotFoundError(f"Медицинская карта с id={record_id} не найдена")
        return record

    def create_record(self, data: MedicalRecordCreate) -> MedicalRecord:
        if self.pets.get_by_id(data.pet_id) is None:
            raise NotFoundError(f"Питомец с id={data.pet_id} не найден")
        if self.employees.get_by_id(data.employee_id) is None:
            raise NotFoundError(f"Сотрудник с id={data.employee_id} не найден")

        appointment = None
        if data.appointment_id is not None:
            appointment = self.appointments.get_by_id(data.appointment_id)
            if appointment is None:
                raise NotFoundError(
                    f"Запись на приём с id={data.appointment_id} не найдена"
                )
            if appointment.pet_id != data.pet_id:
                raise BusinessRuleError(
                    "Питомец не совпадает с питомцем в записи на приём"
                )
            if appointment.employee_id != data.employee_id:
                raise BusinessRuleError(
                    "Сотрудник не совпадает с врачом в записи на приём"
                )
            if appointment.scheduled_at.date() > date.today():
                raise BusinessRuleError(
                    "Нельзя создать медицинскую карту по приёму, "
                    "назначенному на будущую дату"
                )
            if appointment.status == "отменён":
                raise BusinessRuleError(
                    "Нельзя создать медицинскую карту по отменённой записи"
                )
            if self.records.get_by_appointment(appointment.id) is not None:
                raise ConflictError(
                    "По этой записи на приём уже создана медицинская карта"
                )

        record = self.records.add(
            pet_id=data.pet_id,
            employee_id=data.employee_id,
            appointment_id=data.appointment_id,
            visit_date=data.visit_date or date.today(),
            diagnosis=data.diagnosis,
            treatment=data.treatment,
            notes=data.notes,
        )

        if appointment is not None and appointment.status != "завершён":
            self.appointments.update(appointment, status="завершён")

        return record

    def update_record(
        self, record_id: int, data: MedicalRecordUpdate
    ) -> MedicalRecord:
        record = self.get_record(record_id)
        changes = data.model_dump(exclude_unset=True)

        if "visit_date" in changes and changes["visit_date"] is None:
            raise BusinessRuleError("Поле «visit_date» не может быть пустым")

        for field in ("diagnosis", "treatment", "notes"):
            if field in changes and changes[field] is not None:
                changes[field] = changes[field].strip() or None

        return self.records.update(record, **changes)

    def delete_record(self, record_id: int) -> None:
        record = self.get_record(record_id)
        self.records.delete(record)
