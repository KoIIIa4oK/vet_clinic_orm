from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Базовая схема для ответов, которые собираются из ORM-объектов."""

    model_config = ConfigDict(from_attributes=True)
