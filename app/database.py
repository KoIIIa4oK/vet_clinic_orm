from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Файл базы лежит рядом с проектом
DATABASE_URL = "sqlite:///vet_clinic.db"

engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Общий базовый класс для всех моделей."""
    pass
