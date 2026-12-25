from sqlalchemy.orm import Session

from app.models import Employee
from app.repositories import EmployeeRepository
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.exceptions import BusinessRuleError, ConflictError, NotFoundError


class EmployeeService:
    """Бизнес-логика работы с сотрудниками клиники."""

    def __init__(self, session: Session):
        self.session = session
        self.employees = EmployeeRepository(session)

    def list_employees(
        self, skip: int = 0, limit: int = 100, search: str | None = None
    ) -> list[Employee]:
        return self.employees.get_all(skip=skip, limit=limit, search=search)

    def get_employee(self, employee_id: int) -> Employee:
        employee = self.employees.get_by_id(employee_id)
        if employee is None:
            raise NotFoundError(f"Сотрудник с id={employee_id} не найден")
        return employee

    def create_employee(self, data: EmployeeCreate) -> Employee:
        return self.employees.add(
            full_name=data.full_name,
            position=data.position,
            specialization=data.specialization,
            hire_date=data.hire_date,
            base_salary=data.base_salary,
        )

    def update_employee(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        employee = self.get_employee(employee_id)
        changes = data.model_dump(exclude_unset=True)

        for field, title in (("full_name", "ФИО"), ("position", "Должность")):
            if field in changes:
                value = changes[field]
                if value is None or not value.strip():
                    raise BusinessRuleError(f"Поле «{title}» не может быть пустым")
                changes[field] = value.strip()

        if "specialization" in changes and changes["specialization"] is not None:
            changes["specialization"] = changes["specialization"].strip() or None

        if "base_salary" in changes and changes["base_salary"] is None:
            raise BusinessRuleError("Поле «base_salary» не может быть пустым")

        return self.employees.update(employee, **changes)

    def delete_employee(self, employee_id: int) -> None:
        employee = self.get_employee(employee_id)
        if self.employees.has_related_records(employee_id):
            raise ConflictError(
                "Нельзя удалить сотрудника: с ним связаны приёмы, "
                "медицинские карты или расчёты зарплаты"
            )
        self.employees.delete(employee)
