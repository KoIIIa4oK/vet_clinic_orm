from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Supply, SupplyMovement


class SupplyRepository:
    """Репозиторий склада: остатки и движения по позициям."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, supply_id: int) -> Supply | None:
        return self.session.get(Supply, supply_id)

    def get_all(self) -> list[Supply]:
        return list(self.session.scalars(select(Supply)).all())

    def get_low_stock(self) -> list[Supply]:
        stmt = select(Supply).where(Supply.quantity <= Supply.min_quantity)
        return list(self.session.scalars(stmt).all())

    def add(
        self,
        name: str,
        unit: str = "шт",
        quantity: float = 0,
        min_quantity: float = 0,
        price: float = 0,
    ) -> Supply:
        supply = Supply(
            name=name,
            unit=unit,
            quantity=quantity,
            min_quantity=min_quantity,
            price=price,
        )
        self.session.add(supply)
        self.session.commit()
        return supply

    def receive(self, supply_id: int, quantity: float, comment: str | None = None) -> Supply | None:
        """Приход на склад."""
        supply = self.get_by_id(supply_id)
        if supply is None:
            return None

        supply.quantity += quantity
        self.session.add(
            SupplyMovement(
                supply_id=supply.id,
                movement_type="приход",
                quantity=quantity,
                comment=comment,
            )
        )
        self.session.commit()
        return supply

    def issue(self, supply_id: int, quantity: float, comment: str | None = None) -> Supply | None:
        """Расход со склада."""
        supply = self.get_by_id(supply_id)
        if supply is None:
            return None
        if supply.quantity < quantity:
            raise ValueError("На складе недостаточно товара")

        supply.quantity -= quantity
        self.session.add(
            SupplyMovement(
                supply_id=supply.id,
                movement_type="расход",
                quantity=quantity,
                comment=comment,
            )
        )
        self.session.commit()
        return supply
