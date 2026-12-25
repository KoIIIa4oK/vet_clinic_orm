from datetime import datetime

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentStatus,
    AppointmentStatusUpdate,
    AppointmentUpdate,
)
from app.services import AppointmentService

router = APIRouter(prefix="/appointments", tags=["Записи на приём"])


@router.get("", response_model=list[AppointmentRead], summary="Список записей на приём")
def list_appointments(
    pet_id: int | None = Query(None, gt=0),
    employee_id: int | None = Query(None, gt=0),
    status_filter: AppointmentStatus | None = Query(
        None, alias="status", description="Фильтр по статусу"
    ),
    date_from: datetime | None = Query(None, description="Начало периода"),
    date_to: datetime | None = Query(None, description="Конец периода"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return AppointmentService(db).list_appointments(
        pet_id=pet_id,
        employee_id=employee_id,
        status=status_filter,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Записать питомца на приём",
    description=(
        "Создаёт запись на будущее время. Время передаётся без часового пояса "
        "(например, 2026-12-26T10:00:00); значения с суффиксом Z или смещением "
        "отклоняются с кодом 422. У одного сотрудника не может быть двух "
        "активных приёмов с разницей менее 30 минут."
    ),
)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    return AppointmentService(db).create_appointment(payload)


@router.get(
    "/{appointment_id}",
    response_model=AppointmentRead,
    summary="Получить запись на приём",
)
def get_appointment(
    appointment_id: int = Path(gt=0), db: Session = Depends(get_db)
):
    return AppointmentService(db).get_appointment(appointment_id)


@router.patch(
    "/{appointment_id}",
    response_model=AppointmentRead,
    summary="Перенести или прокомментировать запись",
)
def update_appointment(
    payload: AppointmentUpdate,
    appointment_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return AppointmentService(db).update_appointment(appointment_id, payload)


@router.patch(
    "/{appointment_id}/status",
    response_model=AppointmentRead,
    summary="Изменить статус записи",
    description=(
        "Допустимые переходы: «запланирован» → «подтверждён» / «завершён» / "
        "«отменён»; «подтверждён» → «завершён» / «отменён». "
        "Из завершённого или отменённого приёма переходов нет."
    ),
)
def change_appointment_status(
    payload: AppointmentStatusUpdate,
    appointment_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return AppointmentService(db).change_status(appointment_id, payload)


@router.delete(
    "/{appointment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить запись на приём",
)
def delete_appointment(
    appointment_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    AppointmentService(db).delete_appointment(appointment_id)
