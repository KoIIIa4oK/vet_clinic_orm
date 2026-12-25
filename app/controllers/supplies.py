from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.supply import (
    SupplyCreate,
    SupplyMovementCreate,
    SupplyMovementRead,
    SupplyRead,
    SupplyUpdate,
)
from app.services import SupplyService

router = APIRouter(prefix="/supplies", tags=["Склад"])


@router.get("", response_model=list[SupplyRead], summary="Список позиций склада")
def list_supplies(
    search: str | None = Query(None, description="Поиск по наименованию"),
    low_stock: bool = Query(
        False, description="Показать только позиции с остатком ниже минимума"
    ),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return SupplyService(db).list_supplies(
        search=search, low_stock=low_stock, skip=skip, limit=limit
    )


@router.get(
    "/low-stock",
    response_model=list[SupplyRead],
    summary="Позиции с остатком ниже минимального",
)
def list_low_stock(db: Session = Depends(get_db)):
    return SupplyService(db).list_low_stock()


@router.post(
    "",
    response_model=SupplyRead,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить позицию склада",
    description=(
        "Если создаётся позиция с ненулевым остатком, автоматически "
        "формируется движение «приход» с комментарием «Начальный остаток»."
    ),
)
def create_supply(payload: SupplyCreate, db: Session = Depends(get_db)):
    return SupplyService(db).create_supply(payload)


@router.post(
    "/{supply_id}/receive",
    response_model=SupplyRead,
    summary="Оформить приход на склад",
)
def receive_supply(
    payload: SupplyMovementCreate,
    supply_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return SupplyService(db).receive(supply_id, payload)


@router.post(
    "/{supply_id}/issue",
    response_model=SupplyRead,
    summary="Списать со склада",
    description="Операция запрещена, если на складе недостаточно товара.",
)
def issue_supply(
    payload: SupplyMovementCreate,
    supply_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return SupplyService(db).issue(supply_id, payload)


@router.get(
    "/{supply_id}/movements",
    response_model=list[SupplyMovementRead],
    summary="История движений по позиции склада",
)
def list_movements(
    supply_id: int = Path(gt=0), db: Session = Depends(get_db)
):
    return SupplyService(db).list_movements(supply_id)


@router.get("/{supply_id}", response_model=SupplyRead, summary="Получить позицию склада")
def get_supply(supply_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return SupplyService(db).get_supply(supply_id)


@router.patch(
    "/{supply_id}", response_model=SupplyRead, summary="Обновить карточку позиции"
)
def update_supply(
    payload: SupplyUpdate,
    supply_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return SupplyService(db).update_supply(supply_id, payload)


@router.delete(
    "/{supply_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить позицию склада",
)
def delete_supply(
    supply_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    SupplyService(db).delete_supply(supply_id)
