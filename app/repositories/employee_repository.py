from datetime import date

from sqlalchemy import or_, select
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
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Employee.full_name.ilike(pattern),
                    Employee.position.ilike(pattern),
                    Employee.specialization.ilike(pattern),
                )
            )
        return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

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
