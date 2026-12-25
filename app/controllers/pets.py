from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.pet import PetCreate, PetRead, PetUpdate
from app.services import PetService

router = APIRouter(prefix="/pets", tags=["Питомцы"])


@router.get("", response_model=list[PetRead], summary="Список питомцев")
def list_pets(
    owner_id: int | None = Query(None, gt=0, description="Фильтр по владельцу"),
    species: str | None = Query(None, description="Фильтр по виду животного"),
    search: str | None = Query(None, description="Поиск по кличке"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return PetService(db).list_pets(
        owner_id=owner_id,
        species=species,
        search=search,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=PetRead,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить питомца",
)
def create_pet(payload: PetCreate, db: Session = Depends(get_db)):
    return PetService(db).create_pet(payload)


@router.get("/{pet_id}", response_model=PetRead, summary="Получить питомца")
def get_pet(pet_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return PetService(db).get_pet(pet_id)


@router.patch("/{pet_id}", response_model=PetRead, summary="Обновить питомца")
def update_pet(
    payload: PetUpdate,
    pet_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return PetService(db).update_pet(pet_id, payload)


@router.delete(
    "/{pet_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить питомца",
)
def delete_pet(pet_id: int = Path(gt=0), db: Session = Depends(get_db)) -> None:
    PetService(db).delete_pet(pet_id)
