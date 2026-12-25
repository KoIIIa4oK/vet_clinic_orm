from sqlalchemy.orm import Session

from app.models import Owner
from app.repositories import OwnerRepository
from app.schemas.owner import OwnerCreate, OwnerUpdate
from app.services.exceptions import BusinessRuleError, ConflictError, NotFoundError


class OwnerService:
    """Бизнес-логика работы с владельцами питомцев."""

    def __init__(self, session: Session):
        self.session = session
        self.owners = OwnerRepository(session)

    def list_owners(
        self, skip: int = 0, limit: int = 100, search: str | None = None
    ) -> list[Owner]:
        return self.owners.get_all(skip=skip, limit=limit, search=search)

    def get_owner(self, owner_id: int) -> Owner:
        owner = self.owners.get_by_id(owner_id)
        if owner is None:
            raise NotFoundError(f"Владелец с id={owner_id} не найден")
        return owner

    def create_owner(self, data: OwnerCreate) -> Owner:
        if self.owners.get_by_phone(data.phone) is not None:
            raise ConflictError("Владелец с таким телефоном уже существует")
        return self.owners.add(
            full_name=data.full_name,
            phone=data.phone,
            address=data.address,
        )

    def update_owner(self, owner_id: int, data: OwnerUpdate) -> Owner:
        owner = self.get_owner(owner_id)
        changes = data.model_dump(exclude_unset=True)

        for field, title in (("full_name", "ФИО"), ("phone", "Телефон")):
            if field in changes:
                value = changes[field]
                if value is None or not value.strip():
                    raise BusinessRuleError(f"Поле «{title}» не может быть пустым")
                changes[field] = value.strip()

        if "phone" in changes:
            existing = self.owners.get_by_phone(changes["phone"])
            if existing is not None and existing.id != owner.id:
                raise ConflictError("Владелец с таким телефоном уже существует")

        if "address" in changes and changes["address"] is not None:
            changes["address"] = changes["address"].strip() or None

        return self.owners.update(owner, **changes)

    def delete_owner(self, owner_id: int) -> None:
        owner = self.get_owner(owner_id)
        if self.owners.has_pets(owner_id):
            raise ConflictError(
                "Нельзя удалить владельца: у него есть питомцы. "
                "Сначала удалите или передайте питомцев"
            )
        self.owners.delete(owner)
