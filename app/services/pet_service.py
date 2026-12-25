from sqlalchemy.orm import Session

from app.models import Pet
from app.repositories import OwnerRepository, PetRepository
from app.schemas.pet import PetCreate, PetUpdate
from app.services.exceptions import BusinessRuleError, ConflictError, NotFoundError


class PetService:
    """Бизнес-логика работы с питомцами."""

    def __init__(self, session: Session):
        self.session = session
        self.pets = PetRepository(session)
        self.owners = OwnerRepository(session)

    def _ensure_owner(self, owner_id: int) -> None:
        if self.owners.get_by_id(owner_id) is None:
            raise NotFoundError(f"Владелец с id={owner_id} не найден")

    def list_pets(
        self,
        owner_id: int | None = None,
        species: str | None = None,
        search: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Pet]:
        return self.pets.get_filtered(
            owner_id=owner_id,
            species=species,
            search=search,
            skip=skip,
            limit=limit,
        )

    def get_pet(self, pet_id: int) -> Pet:
        pet = self.pets.get_by_id(pet_id)
        if pet is None:
            raise NotFoundError(f"Питомец с id={pet_id} не найден")
        return pet

    def create_pet(self, data: PetCreate) -> Pet:
        self._ensure_owner(data.owner_id)
        return self.pets.add(
            name=data.name,
            species=data.species,
            owner_id=data.owner_id,
            breed=data.breed,
            birth_date=data.birth_date,
        )

    def update_pet(self, pet_id: int, data: PetUpdate) -> Pet:
        pet = self.get_pet(pet_id)
        changes = data.model_dump(exclude_unset=True)

        for field, title in (("name", "Кличка"), ("species", "Вид")):
            if field in changes:
                value = changes[field]
                if value is None or not value.strip():
                    raise BusinessRuleError(f"Поле «{title}» не может быть пустым")
                changes[field] = value.strip()

        if "breed" in changes and changes["breed"] is not None:
            changes["breed"] = changes["breed"].strip() or None

        if "owner_id" in changes:
            if changes["owner_id"] is None:
                raise BusinessRuleError("Поле «owner_id» не может быть пустым")
            self._ensure_owner(changes["owner_id"])

        return self.pets.update(pet.id, **changes)

    def delete_pet(self, pet_id: int) -> None:
        pet = self.get_pet(pet_id)
        if self.pets.has_related_records(pet_id):
            raise ConflictError(
                "Нельзя удалить питомца: по нему уже есть записи на приём "
                "или медицинские карты"
            )
        self.pets.delete(pet.id)
