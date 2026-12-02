from datetime import date, datetime, timedelta

from app.database import SessionLocal
from app.models import Appointment, Employee, MedicalRecord, Owner, Payroll
from app.repositories import PetRepository, SupplyRepository


def main() -> None:
    session = SessionLocal()
    pets = PetRepository(session)
    supplies = SupplyRepository(session)

    # --- владелец и питомцы ---
    owner = Owner(full_name="Петров Пётр", phone="+7-900-111-22-33", address="ул. Ленина, 5")
    session.add(owner)
    session.commit()
    print("Добавлен владелец:", owner)

    barsik = pets.add("Барсик", "кот", owner.id, breed="Британец", birth_date=date(2021, 5, 12))
    murka = pets.add("Мурка", "кошка", owner.id, breed="Беспородная")
    sharik = pets.add("Шарик", "собака", owner.id, breed="Дворняга")
    print("Добавлены питомцы:", barsik, murka, sharik)

    print("Поиск по имени 'Ба':", pets.find_by_name("Ба"))
    print("Питомцы владельца:", pets.get_by_owner(owner.id))
    print("Только кошки:", pets.get_by_species("кошка"))

    barsik = pets.update(barsik.id, breed="Шотландская вислоухая")
    print("Порода Барсика изменена:", barsik.breed)

    # --- сотрудник, приём и карта ---
    vet = Employee(
        full_name="Сидорова Анна",
        position="врач",
        specialization="терапевт",
        hire_date=date(2023, 2, 1),
        base_salary=60000,
    )
    session.add(vet)
    session.commit()
    print("Добавлен сотрудник:", vet)

    appointment = Appointment(
        pet_id=barsik.id,
        employee_id=vet.id,
        scheduled_at=datetime.now() + timedelta(days=1),
        comment="Плановый осмотр",
    )
    session.add(appointment)
    session.commit()
    print("Запись на приём:", appointment)

    record = MedicalRecord(
        pet_id=barsik.id,
        employee_id=vet.id,
        appointment_id=appointment.id,
        diagnosis="Здоров",
        treatment="Осмотр, вакцинация не требуется",
        notes="Рекомендован контроль веса",
    )
    session.add(record)
    session.commit()
    print("Запись в карте:", record)

    # --- склад ---
    vaccine = supplies.add("Вакцина Nobivac", unit="доза", quantity=10, min_quantity=5, price=450)
    supplies.receive(vaccine.id, 20, comment="Поставка от поставщика")
    print("Остаток после прихода:", vaccine.quantity)

    supplies.issue(vaccine.id, 4, comment="Использовано на приёме")
    print("Остаток после расхода:", vaccine.quantity)

    supplies.add("Шприцы 2 мл", unit="шт", quantity=3, min_quantity=10, price=15)
    print("Позиции ниже минимума:", supplies.get_low_stock())

    try:
        supplies.issue(vaccine.id, 100, comment="Списание")
    except ValueError as error:
        print("Ошибка склада:", error)

    # --- зарплата ---
    payroll = Payroll(
        employee_id=vet.id,
        period="2026-11",
        base_salary=vet.base_salary,
        bonus=5000,
        deduction=1000,
    )
    payroll.total = payroll.base_salary + payroll.bonus - payroll.deduction
    session.add(payroll)
    session.commit()
    print("Начислена зарплата:", payroll, "к выплате:", payroll.total)

    # --- удаление ---
    print("Удаление Шарика:", pets.delete(sharik.id))
    print("Питомцев осталось:", len(pets.get_all()))

    session.close()


if __name__ == "__main__":
    main()
