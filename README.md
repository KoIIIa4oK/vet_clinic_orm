# vet_clinic_orm

Учебный проект по предмету «Командное проектирование и разработка».
Предметная область — ветеринарная клиника: владельцы, питомцы, сотрудники,
запись на приём, медицинские карты, склад и расчёт зарплаты.

В проекте показано, как работать с базой через ORM (SQLAlchemy), как вынести
доступ к данным в репозитории и как менять схему базы миграциями (Alembic).

## Стек

- Python 3
- SQLAlchemy 2.0
- Alembic
- SQLite

## Структура

```
app/
  database.py              подключение к базе, сессия, Base
  models/                  модели таблиц
    owner.py               владелец питомца
    pet.py                 питомец
    employee.py            сотрудник клиники
    appointment.py         запись на приём
    medical_record.py      запись в медицинской карте
    supply.py              позиция на складе
    supply_movement.py     движение по складу (приход/расход)
    payroll.py             расчёт зарплаты
  repositories/
    pet_repository.py      репозиторий питомцев
    supply_repository.py   репозиторий склада
examples/
  test_repository.py       проверка методов репозиториев
migrations/                миграции Alembic
docs/
  er_diagram.md            схема данных
```

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## База данных и миграции

Строка подключения лежит в `app/database.py`, сейчас это файл `vet_clinic.db`
рядом с проектом. Чтобы база создалась, примените миграции:

```bash
alembic upgrade head
```

Если поменяли модели, новая миграция создаётся так:

```bash
alembic revision --autogenerate -m "описание изменений"
alembic upgrade head
```

Откатить последнюю миграцию:

```bash
alembic downgrade -1
```

## Проверка работы

```bash
python -m examples.test_repository
```

Скрипт добавляет владельца и питомцев, ищет их, оформляет запись на приём,
заполняет карту, делает приход и расход по складу и считает зарплату.
Результат печатается в консоль.

## Схема данных

Диаграмма «сущность — связь» описана в [docs/er_diagram.md](docs/er_diagram.md).
