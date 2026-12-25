from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Payroll
from app.repositories import EmployeeRepository, PayrollRepository
from app.schemas.payroll import PayrollCreate, PayrollUpdate
from app.services.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)


class PayrollService:
    """Бизнес-логика расчёта и выплаты заработной платы."""

    def __init__(self, session: Session):
        self.session = session
        self.payrolls = PayrollRepository(session)
        self.employees = EmployeeRepository(session)

    @staticmethod
    def _calculate_total(
        base_salary: float, bonus: float, deduction: float
    ) -> float:
        total = round(base_salary + bonus - deduction, 2)
        if total < 0:
            raise BusinessRuleError(
                "Итоговая сумма к выплате не может быть отрицательной"
            )
        return total

    def list_payrolls(
        self,
        employee_id: int | None = None,
        period: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Payroll]:
        return self.payrolls.get_all(
            employee_id=employee_id, period=period, skip=skip, limit=limit
        )

    def get_payroll(self, payroll_id: int) -> Payroll:
        payroll = self.payrolls.get_by_id(payroll_id)
        if payroll is None:
            raise NotFoundError(f"Расчёт зарплаты с id={payroll_id} не найден")
        return payroll

    def create_payroll(self, data: PayrollCreate) -> Payroll:
        employee = self.employees.get_by_id(data.employee_id)
        if employee is None:
            raise NotFoundError(f"Сотрудник с id={data.employee_id} не найден")

        existing = self.payrolls.get_by_employee_period(
            data.employee_id, data.period
        )
        if existing is not None:
            raise ConflictError(
                f"Расчёт зарплаты для сотрудника id={data.employee_id} "
                f"за период {data.period} уже существует"
            )

        base_salary = (
            data.base_salary if data.base_salary is not None else employee.base_salary
        )
        total = self._calculate_total(base_salary, data.bonus, data.deduction)
        return self.payrolls.add(
            employee_id=data.employee_id,
            period=data.period,
            base_salary=base_salary,
            bonus=data.bonus,
            deduction=data.deduction,
            total=total,
        )

    def update_payroll(self, payroll_id: int, data: PayrollUpdate) -> Payroll:
        payroll = self.get_payroll(payroll_id)
        if payroll.paid_at is not None:
            raise ConflictError("Нельзя изменить уже выплаченный расчёт")

        changes = data.model_dump(exclude_unset=True)
        for field, title in (
            ("base_salary", "Оклад"),
            ("bonus", "Премия"),
            ("deduction", "Удержание"),
        ):
            if field in changes and changes[field] is None:
                raise BusinessRuleError(f"Поле «{title}» не может быть пустым")

        base_salary = changes.get("base_salary", payroll.base_salary)
        bonus = changes.get("bonus", payroll.bonus)
        deduction = changes.get("deduction", payroll.deduction)
        changes["total"] = self._calculate_total(base_salary, bonus, deduction)

        return self.payrolls.update(payroll, **changes)

    def pay_payroll(self, payroll_id: int) -> Payroll:
        payroll = self.get_payroll(payroll_id)
        if payroll.paid_at is not None:
            raise ConflictError("Расчёт за этот период уже выплачен")
        return self.payrolls.update(payroll, paid_at=datetime.now())

    def delete_payroll(self, payroll_id: int) -> None:
        payroll = self.get_payroll(payroll_id)
        if payroll.paid_at is not None:
            raise ConflictError("Нельзя удалить уже выплаченный расчёт")
        self.payrolls.delete(payroll)
