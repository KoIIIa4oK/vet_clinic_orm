from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Appointment
from app.repositories import (
    AppointmentRepository,
    EmployeeRepository,
    PetRepository,
)
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentStatusUpdate,
    AppointmentUpdate,
)
from app.services.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "запланирован": {"подтверждён", "завершён", "отменён"},
    "подтверждён": {"завершён", "отменён"},
    "завершён": set(),
    "отменён": set(),
}


class AppointmentService:
    """Бизнес-логика записи на приём."""

    def __init__(self, session: Session):
        self.session = session
        self.appointments = AppointmentRepository(session)
        self.pets = PetRepository(session)
        self.employees = EmployeeRepository(session)

    @staticmethod
    def _format_dt(value: datetime) -> str:
        return value.strftime("%d.%m.%Y %H:%M")

    def _ensure_pet(self, pet_id: int) -> None:
        if self.pets.get_by_id(pet_id) is None:
            raise NotFoundError(f"Питомец с id={pet_id} не найден")

    def _ensure_employee(self, employee_id: int) -> None:
        if self.employees.get_by_id(employee_id) is None:
            raise NotFoundError(f"Сотрудник с id={employee_id} не найден")

    def _ensure_future(self, scheduled_at: datetime) -> None:
        if scheduled_at <= datetime.now():
            raise BusinessRuleError("Время приёма должно быть в будущем")

    def _ensure_no_conflict(
        self,
        employee_id: int,
        scheduled_at: datetime,
        exclude_id: int | None = None,
    ) -> None:
        conflict = self.appointments.find_conflicting(
            employee_id=employee_id,
            scheduled_at=scheduled_at,
            window_minutes=30,
            exclude_id=exclude_id,
        )
        if conflict is not None:
            raise ConflictError(
                "У сотрудника уже есть запись на "
                f"{self._format_dt(conflict.scheduled_at)}. "
                "Интервал между приёмами одного врача должен быть не менее 30 минут"
            )

    def list_appointments(
        self,
        pet_id: int | None = None,
        employee_id: int | None = None,
        status: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        return self.appointments.get_all(
            pet_id=pet_id,
            employee_id=employee_id,
            status=status,
            date_from=date_from,
            date_to=date_to,
            skip=skip,
            limit=limit,
        )

    def get_appointment(self, appointment_id: int) -> Appointment:
        appointment = self.appointments.get_by_id(appointment_id)
        if appointment is None:
            raise NotFoundError(f"Запись на приём с id={appointment_id} не найдена")
        return appointment

    def create_appointment(self, data: AppointmentCreate) -> Appointment:
        self._ensure_pet(data.pet_id)
        self._ensure_employee(data.employee_id)
        self._ensure_future(data.scheduled_at)
        self._ensure_no_conflict(data.employee_id, data.scheduled_at)
        return self.appointments.add(
            pet_id=data.pet_id,
            employee_id=data.employee_id,
            scheduled_at=data.scheduled_at,
            comment=data.comment,
        )

    def update_appointment(
        self, appointment_id: int, data: AppointmentUpdate
    ) -> Appointment:
        appointment = self.get_appointment(appointment_id)
        if appointment.status in ("завершён", "отменён"):
            raise BusinessRuleError(
                "Нельзя изменить завершённый или отменённый приём"
            )
        changes = data.model_dump(exclude_unset=True)

        if "pet_id" in changes:
            if changes["pet_id"] is None:
                raise BusinessRuleError("Поле «pet_id» не может быть пустым")
            self._ensure_pet(changes["pet_id"])

        if "employee_id" in changes:
            if changes["employee_id"] is None:
                raise BusinessRuleError("Поле «employee_id» не может быть пустым")
            self._ensure_employee(changes["employee_id"])

        if "scheduled_at" in changes:
            if changes["scheduled_at"] is None:
                raise BusinessRuleError("Поле «scheduled_at» не может быть пустым")
            self._ensure_future(changes["scheduled_at"])

        if "employee_id" in changes or "scheduled_at" in changes:
            employee_id = changes.get("employee_id", appointment.employee_id)
            scheduled_at = changes.get("scheduled_at", appointment.scheduled_at)
            self._ensure_no_conflict(
                employee_id, scheduled_at, exclude_id=appointment.id
            )

        if "comment" in changes and changes["comment"] is not None:
            changes["comment"] = changes["comment"].strip() or None

        return self.appointments.update(appointment, **changes)

    def change_status(
        self, appointment_id: int, data: AppointmentStatusUpdate
    ) -> Appointment:
        appointment = self.get_appointment(appointment_id)
        new_status = data.status
        current_status = appointment.status

        if new_status == current_status:
            return appointment

        allowed = ALLOWED_TRANSITIONS.get(current_status, set())
        if new_status not in allowed:
            raise BusinessRuleError(
                f"Нельзя перевести приём из статуса «{current_status}» "
                f"в статус «{new_status}»"
            )

        return self.appointments.update(appointment, status=new_status)

    def delete_appointment(self, appointment_id: int) -> None:
        appointment = self.get_appointment(appointment_id)
        if self.appointments.has_medical_records(appointment_id):
            raise ConflictError(
                "Нельзя удалить приём: по нему уже создана медицинская карта"
            )
        self.appointments.delete(appointment)
