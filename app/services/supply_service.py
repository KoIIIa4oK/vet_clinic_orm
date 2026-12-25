from sqlalchemy.orm import Session

from app.models import Supply, SupplyMovement
from app.repositories import SupplyRepository
from app.schemas.supply import SupplyCreate, SupplyMovementCreate, SupplyUpdate
from app.services.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)


class SupplyService:
    """Бизнес-логика складского учёта."""

    def __init__(self, session: Session):
        self.session = session
        self.supplies = SupplyRepository(session)

    def list_supplies(
        self,
        search: str | None = None,
        low_stock: bool = False,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Supply]:
        return self.supplies.get_filtered(
            search=search, low_stock=low_stock, skip=skip, limit=limit
        )

    def list_low_stock(self) -> list[Supply]:
        return self.supplies.get_low_stock()

    def get_supply(self, supply_id: int) -> Supply:
        supply = self.supplies.get_by_id(supply_id)
        if supply is None:
            raise NotFoundError(f"Позиция склада с id={supply_id} не найдена")
        return supply

    def create_supply(self, data: SupplyCreate) -> Supply:
        supply = self.supplies.add(
            name=data.name,
            unit=data.unit,
            quantity=data.quantity,
            min_quantity=data.min_quantity,
            price=data.price,
        )
        if data.quantity > 0:
            self.session.add(
                SupplyMovement(
                    supply_id=supply.id,
                    movement_type="приход",
                    quantity=data.quantity,
                    comment="Начальный остаток",
                )
            )
            self.session.commit()
            self.session.refresh(supply)
        return supply

    def update_supply(self, supply_id: int, data: SupplyUpdate) -> Supply:
        supply = self.get_supply(supply_id)
        changes = data.model_dump(exclude_unset=True)

        for field, title in (("name", "Наименование"), ("unit", "Единица измерения")):
            if field in changes:
                value = changes[field]
                if value is None or not value.strip():
                    raise BusinessRuleError(f"Поле «{title}» не может быть пустым")
                changes[field] = value.strip()

        for field, title in (
            ("min_quantity", "Минимальный остаток"),
            ("price", "Цена"),
        ):
            if field in changes and changes[field] is None:
                raise BusinessRuleError(f"Поле «{title}» не может быть пустым")

        return self.supplies.update(supply, **changes)

    def receive(self, supply_id: int, data: SupplyMovementCreate) -> Supply:
        self.get_supply(supply_id)
        supply = self.supplies.receive(
            supply_id, data.quantity, comment=data.comment
        )
        assert supply is not None
        return supply

    def issue(self, supply_id: int, data: SupplyMovementCreate) -> Supply:
        self.get_supply(supply_id)
        try:
            supply = self.supplies.issue(
                supply_id, data.quantity, comment=data.comment
            )
        except ValueError as error:
            raise BusinessRuleError(str(error)) from error
        assert supply is not None
        return supply

    def list_movements(self, supply_id: int) -> list[SupplyMovement]:
        self.get_supply(supply_id)
        return self.supplies.get_movements(supply_id)

    def delete_supply(self, supply_id: int) -> None:
        supply = self.get_supply(supply_id)
        if self.supplies.has_movements(supply_id):
            raise ConflictError(
                "Нельзя удалить позицию склада: по ней уже есть движения"
            )
        self.supplies.delete(supply)
