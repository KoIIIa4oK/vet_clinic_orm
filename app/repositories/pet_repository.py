from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Pet


class PetRepository:
    """Репозиторий для работы с питомцами.

    Остальной код не знает, как именно SQLAlchemy достаёт данные из базы.
    """

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, pet_id: int) -> Pet | None:
        return self.session.get(Pet, pet_id)

    def get_all(self) -> list[Pet]:
        return list(self.session.scalars(select(Pet)).all())

    def find_by_name(self, text: str) -> list[Pet]:
        stmt = select(Pet).where(Pet.name.ilike(f"%{text}%"))
        return list(self.session.scalars(stmt).all())

    def get_by_owner(self, owner_id: int) -> list[Pet]:
        stmt = select(Pet).where(Pet.owner_id == owner_id)
        return list(self.session.scalars(stmt).all())

    def get_by_species(self, species: str) -> list[Pet]:
        stmt = select(Pet).where(Pet.species == species)
        return list(self.session.scalars(stmt).all())

    def add(
        self,
        name: str,
        species: str,
        owner_id: int,
        breed: str | None = None,
        birth_date: date | None = None,
    ) -> Pet:
        pet = Pet(
            name=name,
            species=species,
            owner_id=owner_id,
            breed=breed,
            birth_date=birth_date,
        )
        self.session.add(pet)
        self.session.commit()
        return pet

    def update(self, pet_id: int, **fields) -> Pet | None:
        pet = self.get_by_id(pet_id)
        if pet is None:
            return None

        for name, value in fields.items():
            if hasattr(pet, name):
                setattr(pet, name, value)

        self.session.commit()
        return pet

    def delete(self, pet_id: int) -> bool:
        pet = self.get_by_id(pet_id)
        if pet is None:
            return False

        self.session.delete(pet)
        self.session.commit()
        return True
