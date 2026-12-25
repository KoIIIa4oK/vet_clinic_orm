# vet_clinic_orm

Учебный проект по дисциплине «Командное проектирование и разработка».
Предметная область — CRM-система ветеринарной клиники: владельцы и питомцы,
сотрудники, записи на приём, медицинские карты, складской учёт и расчёт
заработной платы.

В лабораторной работе №4 в проекте появились ORM-модели (SQLAlchemy 2.1),
репозитории и миграции Alembic. В лабораторной работе №5 добавлены REST API,
слой схем валидации (Pydantic 2) и слой сервисов с бизнес-логикой (FastAPI).

## Стек

- Python 3.13+ (проверено на Python 3.13 и 3.14)
- FastAPI 0.168 + Uvicorn 0.58 (ASGI-сервер, OpenAPI/Swagger)
- Pydantic 2.14 (схемы запросов и ответов)
- SQLAlchemy 2.1 (ORM, сессии, транзакции)
- Alembic 1.20 (миграции)
- SQLite (`vet_clinic.db`)
- pytest 9 + TestClient (тесты)
- Postman (ручная проверка запросов)

## Послойная архитектура

```
Клиент: Postman / Swagger UI / будущий React-фронтенд
        │ HTTP + JSON
        ▼
Контроллеры (app/controllers/) ──► Схемы Pydantic (app/schemas/)
        │                            валидация запросов и сериализация ответов
        ▼
Сервисы (app/services/) ──► исключения предметной области (400 / 404 / 409)
        │
        ▼
Репозитории (app/repositories/)
        │ SQLAlchemy 2.1 ORM
        ▼
SQLite (vet_clinic.db) ◄── миграции Alembic (migrations/)
```

- **Контроллеры** (`app/controllers/`) принимают HTTP-запросы, описывают
  маршруты, коды ответов и документацию OpenAPI, но не содержат бизнес-правил.
- **Схемы** (`app/schemas/`) проверяют входные данные и определяют формат
  ответа. Например, дата рождения питомца не может быть в будущем, период
  зарплаты должен иметь формат `ГГГГ-ММ`, телефон нормализуется (пробелы,
  дефисы и скобки удаляются), а время приёма с часовым поясом (`Z` или
  смещением) отклоняется с кодом 422.
- **Сервисы** (`app/services/`) реализуют бизнес-логику: запрет пересечения
  приёмов одного врача, допустимые переходы статусов, автоматическое завершение
  приёма при создании медицинской карты (только по приёму не позже сегодняшней
  даты), контроль остатков склада, расчёт зарплаты и запрет повторных начислений.
- **Репозитории** (`app/repositories/`) инкапсулируют запросы к базе данных,
  включая регистронезависимый поиск по кириллице средствами Python и создание
  начального прихода склада в `SupplyRepository.add()`.
- **Сквозные механизмы**: `app/dependencies.py` (сессия на запрос),
  `app/database.py` (подключение и `SessionLocal`), обработчик ошибок
  `ServiceError` в `app/main.py`, OpenAPI `/docs` и `/redoc`, тесты `tests/`.

Подробное описание слоёв и схема приведены в
[docs/architecture.md](docs/architecture.md).

## Структура

```
app/
  main.py                  создание FastAPI-приложения, /health, /docs, обработка ошибок
  database.py              подключение к базе, SessionLocal, Base
  dependencies.py          зависимость get_db() — сессия на один запрос
  models/                  ORM-модели таблиц
  schemas/                 Pydantic-схемы запросов и ответов
  controllers/             FastAPI-роутеры (REST-контроллеры)
  services/                бизнес-логика и исключения предметной области
  repositories/            доступ к данным через SQLAlchemy
migrations/                миграции Alembic
tests/                     API-тесты (pytest + TestClient)
postman/                   коллекция запросов Postman
examples/
  test_repository.py       проверка репозиториев из лабораторной работы №4
docs/
  architecture.md          описание послойной архитектуры
  er_diagram.md            ER-диаграмма
```

## Установка и запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

После запуска сервис доступен по адресу `http://127.0.0.1:8000`:

- `GET /health` — проверка состояния;
- `GET /docs` — интерактивная документация Swagger UI;
- `GET /redoc` — альтернативная документация ReDoc;
- `GET /openapi.json` — спецификация OpenAPI;
- `/api/v1/...` — конечные точки REST API.

## Основные конечные точки

| Ресурс | Маршруты | Особенности бизнес-логики |
|---|---|---|
| Владельцы | `GET/POST /api/v1/owners`, `GET/PATCH/DELETE /api/v1/owners/{id}` | нормализация телефона и его уникальность; поиск по ФИО/телефону без учёта регистра (включая кириллицу); нельзя удалить владельца с питомцами |
| Питомцы | `GET/POST /api/v1/pets`, `GET/PATCH/DELETE /api/v1/pets/{id}` | фильтры по владельцу, виду и кличке (регистронезависимый поиск по кириллице); дата рождения не в будущем |
| Сотрудники | `GET/POST /api/v1/employees`, `GET/PATCH/DELETE /api/v1/employees/{id}` | поиск без учёта регистра (включая кириллицу); нельзя удалить сотрудника со связанными документами |
| Приёмы | `GET/POST /api/v1/appointments`, `GET/PATCH/DELETE /api/v1/appointments/{id}`, `PATCH .../{id}/status` | время в будущем и без часового пояса (иначе 422); интервал между приёмами врача ≥ 30 минут; допустимые переходы статусов; завершённый/отменённый приём нельзя изменять |
| Медкарты | `GET/POST /api/v1/medical-records`, `GET/PATCH/DELETE /api/v1/medical-records/{id}` | проверка питомца и врача по приёму; приём становится «завершён»; одна карта на приём; нельзя создать карту по отменённому приёму и приёму на будущую дату |
| Склад | `GET/POST /api/v1/supplies`, `GET/PATCH/DELETE /api/v1/supplies/{id}`, `POST .../{id}/receive`, `POST .../{id}/issue`, `GET .../{id}/movements`, `GET /api/v1/supplies/low-stock` | поиск без учёта регистра; запрет отрицательного остатка; история движений; позиции ниже минимума |
| Зарплата | `GET/POST /api/v1/payrolls`, `GET/PATCH/DELETE /api/v1/payrolls/{id}`, `POST .../{id}/pay` | итог = оклад + премия − удержание; один расчёт на сотрудника за период; выплаченный расчёт нельзя менять и удалять |

Полный список — в Swagger UI (`/docs`) или в коллекции
`postman/vet_clinic_api.postman_collection.json`.

## Проверка

Автоматические тесты (8 интеграционных тестов API):

```bash
python -m pytest -q
```

Ручная проверка репозиториев из лабораторной работы №4:

```bash
python -m examples.test_repository
```

Импорт коллекции Postman: `postman/vet_clinic_api.postman_collection.json`.
Переменная коллекции `base_url` по умолчанию равна `http://127.0.0.1:8000`.

## Схема данных

ER-диаграмма описана в [docs/er_diagram.md](docs/er_diagram.md).
