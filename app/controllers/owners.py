from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.owner import OwnerCreate, OwnerRead, OwnerUpdate
from app.services import OwnerService

router = APIRouter(prefix="/owners", tags=["Владельцы"])


@router.get("", response_model=list[OwnerRead], summary="Список владельцев")
def list_owners(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: str | None = Query(None, description="Поиск по ФИО или телефону"),
    db: Session = Depends(get_db),
):
    return OwnerService(db).list_owners(skip=skip, limit=limit, search=search)


@router.post(
    "",
    response_model=OwnerRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать владельца",
)
def create_owner(payload: OwnerCreate, db: Session = Depends(get_db)):
    return OwnerService(db).create_owner(payload)


@router.get("/{owner_id}", response_model=OwnerRead, summary="Получить владельца")
def get_owner(
    owner_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return OwnerService(db).get_owner(owner_id)


@router.patch(
    "/{owner_id}", response_model=OwnerRead, summary="Обновить владельца"
)
def update_owner(
    payload: OwnerUpdate,
    owner_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return OwnerService(db).update_owner(owner_id, payload)


@router.delete(
    "/{owner_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить владельца",
)
def delete_owner(
    owner_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> None:
    OwnerService(db).delete_owner(owner_id)
