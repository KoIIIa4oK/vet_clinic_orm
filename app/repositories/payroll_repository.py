from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Payroll


class PayrollRepository:
    """Репозиторий расчётов заработной платы."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, payroll_id: int) -> Payroll | None:
        return self.session.get(Payroll, payroll_id)

    def get_all(
        self,
        employee_id: int | None = None,
        period: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Payroll]:
        stmt = select(Payroll).order_by(Payroll.period.desc(), Payroll.id.desc())
        if employee_id is not None:
            stmt = stmt.where(Payroll.employee_id == employee_id)
        if period:
            stmt = stmt.where(Payroll.period == period)
        return list(self.session.scalars(stmt.offset(skip).limit(limit)).all())

    def get_by_employee_period(
        self, employee_id: int, period: str
    ) -> Payroll | None:
        stmt = select(Payroll).where(
            Payroll.employee_id == employee_id, Payroll.period == period
        )
        return self.session.scalar(stmt)

    def add(
        self,
        employee_id: int,
        period: str,
        base_salary: float,
        bonus: float,
        deduction: float,
        total: float,
        paid_at: datetime | None = None,
    ) -> Payroll:
        payroll = Payroll(
            employee_id=employee_id,
            period=period,
            base_salary=base_salary,
            bonus=bonus,
            deduction=deduction,
            total=total,
            paid_at=paid_at,
        )
        self.session.add(payroll)
        self.session.commit()
        self.session.refresh(payroll)
        return payroll

    def update(self, payroll: Payroll, **fields) -> Payroll:
        for name, value in fields.items():
            if hasattr(payroll, name):
                setattr(payroll, name, value)
        self.session.commit()
        self.session.refresh(payroll)
        return payroll

    def delete(self, payroll: Payroll) -> None:
        self.session.delete(payroll)
        self.session.commit()
