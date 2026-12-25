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

    def get_filtered(
        self,
        search: str | None = None,
        low_stock: bool = False,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Supply]:
        stmt = select(Supply).order_by(Supply.id)
        if low_stock:
            stmt = stmt.where(Supply.quantity <= Supply.min_quantity)
        needle = (search or "").strip().casefold()
        if not needle:
            return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

        # Регистронезависимый поиск по кириллице выполняется в Python,
        # поскольку SQLite LIKE/lower() не работают с регистром кириллицы.
        supplies = list(self.session.scalars(stmt).all())
        filtered = [supply for supply in supplies if needle in supply.name.casefold()]
        return filtered[skip:skip + limit]

    def get_movements(self, supply_id: int) -> list[SupplyMovement]:
        stmt = (
            select(SupplyMovement)
            .where(SupplyMovement.supply_id == supply_id)
            .order_by(SupplyMovement.moved_at.desc(), SupplyMovement.id.desc())
        )
        return list(self.session.scalars(stmt).all())

    def has_movements(self, supply_id: int) -> bool:
        stmt = (
            select(SupplyMovement.id)
            .where(SupplyMovement.supply_id == supply_id)
            .limit(1)
        )
        return self.session.scalar(stmt) is not None

    def update(self, supply: Supply, **fields) -> Supply:
        for name, value in fields.items():
            if hasattr(supply, name):
                setattr(supply, name, value)
        self.session.commit()
        self.session.refresh(supply)
        return supply

    def delete(self, supply: Supply) -> None:
        self.session.delete(supply)
        self.session.commit()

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
        self.session.flush()
        if quantity > 0:
            self.session.add(
                SupplyMovement(
                    supply_id=supply.id,
                    movement_type="приход",
                    quantity=quantity,
                    comment="Начальный остаток",
                )
            )
        self.session.commit()
        self.session.refresh(supply)
        return supply

    def receive(self, supply_id: int, quantity: float, comment: str | None = None) -> Supply | None:
        """Приход на склад."""
        supply = self.get_by_id(supply_id)
        if supply is None:
            return None
        if quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")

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
        if quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")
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
