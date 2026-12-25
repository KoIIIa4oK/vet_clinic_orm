from sqlalchemy import or_, select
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
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(Owner.full_name.ilike(pattern), Owner.phone.ilike(pattern))
            )
        return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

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
