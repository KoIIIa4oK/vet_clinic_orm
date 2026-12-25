from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment, Employee, MedicalRecord, Payroll


class EmployeeRepository:
    """Репозиторий сотрудников ветеринарной клиники."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, employee_id: int) -> Employee | None:
        return self.session.get(Employee, employee_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
    ) -> list[Employee]:
        stmt = select(Employee).order_by(Employee.id)
        needle = (search or "").strip().casefold()
        if not needle:
            return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

        # SQLite не понимает регистр кириллицы в lower()/LIKE,
        # поэтому поиск по ФИО, должности и специализации идёт в Python.
        employees = list(self.session.scalars(stmt).all())
        filtered = [
            employee
            for employee in employees
            if needle in employee.full_name.casefold()
            or needle in employee.position.casefold()
            or (
                employee.specialization is not None
                and needle in employee.specialization.casefold()
            )
        ]
        return filtered[skip:skip + limit]

    def add(
        self,
        full_name: str,
        position: str,
        specialization: str | None = None,
        hire_date: date | None = None,
        base_salary: float = 0,
    ) -> Employee:
        employee = Employee(
            full_name=full_name,
            position=position,
            specialization=specialization,
            hire_date=hire_date,
            base_salary=base_salary,
        )
        self.session.add(employee)
        self.session.commit()
        self.session.refresh(employee)
        return employee

    def update(self, employee: Employee, **fields) -> Employee:
        for name, value in fields.items():
            if hasattr(employee, name):
                setattr(employee, name, value)
        self.session.commit()
        self.session.refresh(employee)
        return employee

    def delete(self, employee: Employee) -> None:
        self.session.delete(employee)
        self.session.commit()

    def has_related_records(self, employee_id: int) -> bool:
        for model in (Appointment, MedicalRecord, Payroll):
            stmt = select(model.id).where(model.employee_id == employee_id).limit(1)
            if self.session.scalar(stmt) is not None:
                return True
        return False
