from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.services.appointment_service as appointment_service_module
import app.services.medical_record_service as medical_record_service_module
from app.database import Base
from app.dependencies import get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def future(days: int = 3, hour: int = 10, minutes: int = 0) -> str:
    value = (datetime.now() + timedelta(days=days)).replace(
        hour=hour, minute=minutes, second=0, microsecond=0
    )
    return value.isoformat()


class FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 26, 9, 0, 0)


class FixedDate(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 26)


def fix_clock(monkeypatch) -> None:
    """Фиксирует текущие дату и время для проверки правил по датам приёма."""
    monkeypatch.setattr(appointment_service_module, "datetime", FixedDateTime)
    monkeypatch.setattr(medical_record_service_module, "date", FixedDate)


def create_owner(
    client: TestClient,
    full_name: str = "Иванова Анна Сергеевна",
    phone: str = "+7-900-111-22-33",
) -> dict:
    response = client.post(
        "/api/v1/owners",
        json={
            "full_name": full_name,
            "phone": phone,
            "address": "г. Владимир, ул. Мира, 5",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_pet(client: TestClient, owner_id: int, name: str = "Барсик") -> dict:
    response = client.post(
        "/api/v1/pets",
        json={
            "name": name,
            "species": "кот",
            "breed": "британец",
            "birth_date": "2022-05-12",
            "owner_id": owner_id,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_employee(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/employees",
        json={
            "full_name": "Петров Иван Сергеевич",
            "position": "врач",
            "specialization": "терапевт",
            "hire_date": "2023-02-01",
            "base_salary": 60000,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_appointment(
    client: TestClient, pet_id: int, employee_id: int, scheduled_at: str
) -> dict:
    response = client.post(
        "/api/v1/appointments",
        json={
            "pet_id": pet_id,
            "employee_id": employee_id,
            "scheduled_at": scheduled_at,
            "comment": "Первичный осмотр",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_health_and_openapi(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    schema = client.get("/openapi.json").json()
    assert schema["info"]["title"] == "Vet Clinic API"
    assert "/api/v1/owners" in schema["paths"]
    assert "/api/v1/supplies/{supply_id}/issue" in schema["paths"]


def test_owners_crud_search_and_unique_phone(client: TestClient):
    owner = create_owner(client)
    assert owner["phone"] == "+79001112233"

    # Тот же номер без форматирования должен считаться дубликатом.
    duplicate = client.post(
        "/api/v1/owners",
        json={"full_name": "Другой Владелец", "phone": "+79001112233"},
    )
    assert duplicate.status_code == 409

    second = client.post(
        "/api/v1/owners",
        json={"full_name": "Сидоров Пётр Иванович", "phone": "+7 (900) 222-33-44"},
    )
    assert second.status_code == 201
    assert second.json()["phone"] == "+79002223344"

    # Поиск по кириллице не зависит от регистра.
    found = client.get("/api/v1/owners", params={"search": "пётр"})
    assert found.status_code == 200
    assert [item["id"] for item in found.json()] == [second.json()["id"]]

    found_owner = client.get("/api/v1/owners", params={"search": "иванова"})
    assert [item["id"] for item in found_owner.json()] == [owner["id"]]

    found_by_phone = client.get("/api/v1/owners", params={"search": "900 111"})
    assert [item["id"] for item in found_by_phone.json()] == [owner["id"]]

    updated = client.patch(
        f"/api/v1/owners/{owner['id']}", json={"address": "г. Владимир, ул. Ленина, 1"}
    )
    assert updated.status_code == 200
    assert updated.json()["address"] == "г. Владимир, ул. Ленина, 1"

    deleted = client.delete(f"/api/v1/owners/{second.json()['id']}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/owners/{second.json()['id']}").status_code == 404


def test_pets_validation_filters_and_delete_rules(client: TestClient):
    missing_owner = client.post(
        "/api/v1/pets", json={"name": "Шарик", "species": "собака", "owner_id": 999}
    )
    assert missing_owner.status_code == 404

    owner = create_owner(client)
    pet = create_pet(client, owner["id"])

    future_birth = client.post(
        "/api/v1/pets",
        json={
            "name": "Малыш",
            "species": "кот",
            "birth_date": (datetime.now().date() + timedelta(days=1)).isoformat(),
            "owner_id": owner["id"],
        },
    )
    assert future_birth.status_code == 422

    filtered = client.get(
        "/api/v1/pets",
        params={"owner_id": owner["id"], "species": "кот", "search": "барс"},
    )
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()] == [pet["id"]]

    updated = client.patch(
        f"/api/v1/pets/{pet['id']}", json={"breed": "шотландская вислоухая"}
    )
    assert updated.status_code == 200
    assert updated.json()["breed"] == "шотландская вислоухая"

    blocked_owner = client.delete(f"/api/v1/owners/{owner['id']}")
    assert blocked_owner.status_code == 409

    assert client.delete(f"/api/v1/pets/{pet['id']}").status_code == 204
    assert client.delete(f"/api/v1/owners/{owner['id']}").status_code == 204


def test_appointments_business_rules_and_statuses(client: TestClient):
    owner = create_owner(client)
    pet = create_pet(client, owner["id"])
    employee = create_employee(client)

    first = create_appointment(client, pet["id"], employee["id"], future(hour=10))
    assert first["status"] == "запланирован"

    conflict = client.post(
        "/api/v1/appointments",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "scheduled_at": future(hour=10, minutes=20),
        },
    )
    assert conflict.status_code == 409

    second = create_appointment(
        client, pet["id"], employee["id"], future(hour=10, minutes=45)
    )

    past = client.post(
        "/api/v1/appointments",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "scheduled_at": (datetime.now() - timedelta(days=1)).isoformat(),
        },
    )
    assert past.status_code == 400

    move_conflict = client.patch(
        f"/api/v1/appointments/{second['id']}",
        json={"scheduled_at": future(hour=10, minutes=20)},
    )
    assert move_conflict.status_code == 409

    confirmed = client.patch(
        f"/api/v1/appointments/{first['id']}/status",
        json={"status": "подтверждён"},
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "подтверждён"

    cancelled = client.patch(
        f"/api/v1/appointments/{first['id']}/status",
        json={"status": "отменён"},
    )
    assert cancelled.status_code == 200

    invalid_transition = client.patch(
        f"/api/v1/appointments/{first['id']}/status",
        json={"status": "подтверждён"},
    )
    assert invalid_transition.status_code == 400

    edit_cancelled = client.patch(
        f"/api/v1/appointments/{first['id']}",
        json={"comment": "Попытка изменить отменённый приём"},
    )
    assert edit_cancelled.status_code == 400

    moved = client.patch(
        f"/api/v1/appointments/{second['id']}",
        json={"scheduled_at": future(hour=10, minutes=20)},
    )
    assert moved.status_code == 200

    filtered = client.get(
        "/api/v1/appointments",
        params={"employee_id": employee["id"], "status": "запланирован"},
    )
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()] == [second["id"]]


def test_medical_record_completes_appointment_and_checks_links(
    client: TestClient, monkeypatch
):
    fix_clock(monkeypatch)
    owner = create_owner(client)
    pet = create_pet(client, owner["id"])
    other_pet = create_pet(client, owner["id"], name="Мурка")
    employee = create_employee(client)
    appointment = create_appointment(
        client, pet["id"], employee["id"], "2026-12-26T11:00:00"
    )

    record = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "appointment_id": appointment["id"],
            "diagnosis": "Отит наружного уха",
            "treatment": "Обработка ушного канала, капли 2 раза в день 7 дней",
            "notes": "Повторный осмотр через 7 дней",
        },
    )
    assert record.status_code == 201, record.text
    assert record.json()["visit_date"] == "2026-12-26"

    appointment_after = client.get(f"/api/v1/appointments/{appointment['id']}")
    assert appointment_after.json()["status"] == "завершён"

    duplicate = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "appointment_id": appointment["id"],
            "diagnosis": "Повторная карта",
        },
    )
    assert duplicate.status_code == 409

    blocked_delete = client.delete(f"/api/v1/appointments/{appointment['id']}")
    assert blocked_delete.status_code == 409

    second_appointment = create_appointment(
        client, pet["id"], employee["id"], "2026-12-26T13:00:00"
    )
    mismatch = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": other_pet["id"],
            "employee_id": employee["id"],
            "appointment_id": second_appointment["id"],
        },
    )
    assert mismatch.status_code == 400

    cancelled_appointment = create_appointment(
        client, pet["id"], employee["id"], "2026-12-26T15:00:00"
    )
    client.patch(
        f"/api/v1/appointments/{cancelled_appointment['id']}/status",
        json={"status": "отменён"},
    )
    cancelled_record = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "appointment_id": cancelled_appointment["id"],
        },
    )
    assert cancelled_record.status_code == 400

    updated = client.patch(
        f"/api/v1/medical-records/{record.json()['id']}",
        json={"notes": "Повторный осмотр через 10 дней"},
    )
    assert updated.status_code == 200
    assert updated.json()["notes"] == "Повторный осмотр через 10 дней"

    assert client.delete(f"/api/v1/medical-records/{record.json()['id']}").status_code == 204
    assert client.delete(f"/api/v1/appointments/{appointment['id']}").status_code == 204


def test_future_appointment_medical_record_and_timezone_validation(
    client: TestClient, monkeypatch
):
    fix_clock(monkeypatch)
    owner = create_owner(client)
    pet = create_pet(client, owner["id"])
    employee = create_employee(client)

    # Время с часовым поясом отклоняется схемой, а не падает с ошибкой 500.
    for value in ("2026-12-28T10:00:00Z", "2026-12-28T10:00:00+03:00"):
        bad_time = client.post(
            "/api/v1/appointments",
            json={
                "pet_id": pet["id"],
                "employee_id": employee["id"],
                "scheduled_at": value,
            },
        )
        assert bad_time.status_code == 422, bad_time.text
        assert "без часового пояса" in bad_time.text

    future_appointment = create_appointment(
        client, pet["id"], employee["id"], "2026-12-28T10:00:00"
    )

    patch_bad_time = client.patch(
        f"/api/v1/appointments/{future_appointment['id']}",
        json={"scheduled_at": "2026-12-28T11:00:00Z"},
    )
    assert patch_bad_time.status_code == 422

    # На 26.12 приём на 28.12 ещё не наступил: карту создать нельзя,
    # статус приёма остаётся прежним.
    early_record = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "appointment_id": future_appointment["id"],
            "diagnosis": "Попытка закрыть будущий приём",
        },
    )
    assert early_record.status_code == 400, early_record.text
    assert "будущую дату" in early_record.json()["detail"]
    after_reject = client.get(f"/api/v1/appointments/{future_appointment['id']}")
    assert after_reject.json()["status"] == "запланирован"

    # После переноса на сегодняшнюю дату карта создаётся и приём завершается.
    moved = client.patch(
        f"/api/v1/appointments/{future_appointment['id']}",
        json={"scheduled_at": "2026-12-26T12:00:00"},
    )
    assert moved.status_code == 200
    today_record = client.post(
        "/api/v1/medical-records",
        json={
            "pet_id": pet["id"],
            "employee_id": employee["id"],
            "appointment_id": future_appointment["id"],
            "diagnosis": "Отит наружного уха",
        },
    )
    assert today_record.status_code == 201, today_record.text
    after_record = client.get(f"/api/v1/appointments/{future_appointment['id']}")
    assert after_record.json()["status"] == "завершён"


def test_supplies_movements_low_stock_and_delete_rules(client: TestClient):
    created = client.post(
        "/api/v1/supplies",
        json={
            "name": "Вакцина Nobivac",
            "unit": "доза",
            "quantity": 10,
            "min_quantity": 5,
            "price": 450,
        },
    )
    assert created.status_code == 201
    supply = created.json()
    assert supply["is_low_stock"] is False

    found = client.get("/api/v1/supplies", params={"search": "вакцина"})
    assert found.status_code == 200
    assert [item["id"] for item in found.json()] == [supply["id"]]

    # Начальный остаток создаётся в репозитории вместе с движением «приход».
    initial_movements = client.get(f"/api/v1/supplies/{supply['id']}/movements")
    assert len(initial_movements.json()) == 1
    assert initial_movements.json()[0]["movement_type"] == "приход"
    assert initial_movements.json()[0]["comment"] == "Начальный остаток"

    received = client.post(
        f"/api/v1/supplies/{supply['id']}/receive",
        json={"quantity": 20, "comment": "Поставка от ветеринарного склада"},
    )
    assert received.status_code == 200
    assert received.json()["quantity"] == 30

    issued = client.post(
        f"/api/v1/supplies/{supply['id']}/issue",
        json={"quantity": 4, "comment": "Использовано на приёме"},
    )
    assert issued.status_code == 200
    assert issued.json()["quantity"] == 26

    too_much = client.post(
        f"/api/v1/supplies/{supply['id']}/issue", json={"quantity": 100}
    )
    assert too_much.status_code == 400
    assert "недостаточно" in too_much.json()["detail"].lower()

    low = client.post(
        "/api/v1/supplies",
        json={
            "name": "Бинт 5 м",
            "unit": "шт",
            "quantity": 3,
            "min_quantity": 10,
            "price": 25,
        },
    )
    assert low.status_code == 201
    assert low.json()["is_low_stock"] is True

    low_stock = client.get("/api/v1/supplies/low-stock")
    assert low_stock.status_code == 200
    assert [item["id"] for item in low_stock.json()] == [low.json()["id"]]

    movements = client.get(f"/api/v1/supplies/{supply['id']}/movements")
    assert movements.status_code == 200
    assert len(movements.json()) == 3
    assert {item["movement_type"] for item in movements.json()} == {"приход", "расход"}

    updated = client.patch(
        f"/api/v1/supplies/{supply['id']}", json={"price": 480}
    )
    assert updated.status_code == 200
    assert updated.json()["price"] == 480

    assert client.delete(f"/api/v1/supplies/{supply['id']}").status_code == 409

    empty = client.post(
        "/api/v1/supplies",
        json={"name": "Одноразовый шприц", "unit": "шт", "quantity": 0},
    )
    assert client.delete(f"/api/v1/supplies/{empty.json()['id']}").status_code == 204


def test_payroll_calculation_payment_and_restrictions(client: TestClient):
    employee = create_employee(client)

    found = client.get("/api/v1/employees", params={"search": "петров"})
    assert found.status_code == 200
    assert [item["id"] for item in found.json()] == [employee["id"]]

    created = client.post(
        "/api/v1/payrolls",
        json={
            "employee_id": employee["id"],
            "period": "2026-12",
            "bonus": 5000,
            "deduction": 1000,
        },
    )
    assert created.status_code == 201, created.text
    payroll = created.json()
    assert payroll["base_salary"] == 60000
    assert payroll["total"] == 64000
    assert payroll["paid_at"] is None

    duplicate = client.post(
        "/api/v1/payrolls",
        json={"employee_id": employee["id"], "period": "2026-12"},
    )
    assert duplicate.status_code == 409

    updated = client.patch(
        f"/api/v1/payrolls/{payroll['id']}", json={"bonus": 8000}
    )
    assert updated.status_code == 200
    assert updated.json()["total"] == 67000

    negative = client.post(
        "/api/v1/payrolls",
        json={
            "employee_id": employee["id"],
            "period": "2026-11",
            "base_salary": 1000,
            "deduction": 2000,
        },
    )
    assert negative.status_code == 400

    paid = client.post(f"/api/v1/payrolls/{payroll['id']}/pay")
    assert paid.status_code == 200
    assert paid.json()["paid_at"] is not None

    edit_paid = client.patch(
        f"/api/v1/payrolls/{payroll['id']}", json={"bonus": 10000}
    )
    assert edit_paid.status_code == 409
    assert client.delete(f"/api/v1/payrolls/{payroll['id']}").status_code == 409

    assert client.delete(f"/api/v1/employees/{employee['id']}").status_code == 409
