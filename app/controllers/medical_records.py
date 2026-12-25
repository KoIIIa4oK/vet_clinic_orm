from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.medical_record import (
    MedicalRecordCreate,
    MedicalRecordRead,
    MedicalRecordUpdate,
)
from app.services import MedicalRecordService

router = APIRouter(prefix="/medical-records", tags=["Медицинские карты"])


@router.get(
    "", response_model=list[MedicalRecordRead], summary="Список медицинских карт"
)
def list_records(
    pet_id: int | None = Query(None, gt=0),
    employee_id: int | None = Query(None, gt=0),
    appointment_id: int | None = Query(None, gt=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return MedicalRecordService(db).list_records(
        pet_id=pet_id,
        employee_id=employee_id,
        appointment_id=appointment_id,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=MedicalRecordRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать запись в медицинской карте",
    description=(
        "Если указана запись на приём, проверяется совпадение питомца и врача, "
        "что дата приёма не позже сегодняшней, а сама запись переводится в "
        "статус «завершён». По отменённому приёму и по приёму на будущую дату "
        "карта не создаётся; повторная карта по одному приёму запрещена."
    ),
)
def create_record(payload: MedicalRecordCreate, db: Session = Depends(get_db)):
    return MedicalRecordService(db).create_record(payload)


@router.get(
    "/{record_id}",
    response_model=MedicalRecordRead,
    summary="Получить запись медицинской карты",
)
def get_record(record_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return MedicalRecordService(db).get_record(record_id)


@router.patch(
    "/{record_id}",
    response_model=MedicalRecordRead,
    summary="Обновить медицинскую карту",
)
def update_record(
    payload: MedicalRecordUpdate,
    record_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return MedicalRecordService(db).update_record(record_id, payload)


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить запись медицинской карты",
)
def delete_record(
    record_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    MedicalRecordService(db).delete_record(record_id)
