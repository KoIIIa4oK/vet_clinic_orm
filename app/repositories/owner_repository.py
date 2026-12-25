import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Owner, Pet


class OwnerRepository:
    """Репозиторий владельцев питомцев."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, owner_id: int) -> Owner | None:
        return self.session.get(Owner, owner_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
    ) -> list[Owner]:
        stmt = select(Owner).order_by(Owner.id)
        needle = (search or "").strip().casefold()
        if not needle:
            return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

        # SQLite lower()/LIKE не понижают регистр кириллицы, поэтому поиск
        # по ФИО и телефону выполняется средствами Python.
        digits = re.sub(r"\D", "", needle)
        owners = list(self.session.scalars(stmt).all())
        filtered = [
            owner
            for owner in owners
            if needle in owner.full_name.casefold()
            or needle in owner.phone.casefold()
            or (bool(digits) and digits in re.sub(r"\D", "", owner.phone))
        ]
        return filtered[skip:skip + limit]

    def get_by_phone(self, phone: str) -> Owner | None:
        stmt = select(Owner).where(Owner.phone == phone)
        return self.session.scalar(stmt)

    def add(self, full_name: str, phone: str, address: str | None = None) -> Owner:
        owner = Owner(full_name=full_name, phone=phone, address=address)
        self.session.add(owner)
        self.session.commit()
        self.session.refresh(owner)
        return owner

    def update(self, owner: Owner, **fields) -> Owner:
        for name, value in fields.items():
            if hasattr(owner, name):
                setattr(owner, name, value)
        self.session.commit()
        self.session.refresh(owner)
        return owner

    def delete(self, owner: Owner) -> None:
        self.session.delete(owner)
        self.session.commit()

    def has_pets(self, owner_id: int) -> bool:
        stmt = select(Pet.id).where(Pet.owner_id == owner_id).limit(1)
        return self.session.scalar(stmt) is not None
