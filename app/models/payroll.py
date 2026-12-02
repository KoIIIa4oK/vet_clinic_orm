from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Payroll(Base):
    __tablename__ = "payrolls"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    base_salary: Mapped[float] = mapped_column(default=0)
    bonus: Mapped[float] = mapped_column(default=0)
    deduction: Mapped[float] = mapped_column(default=0)
    total: Mapped[float] = mapped_column(default=0)
    paid_at: Mapped[datetime | None]

    employee: Mapped["Employee"] = relationship(back_populates="payrolls")

    def __repr__(self) -> str:
        return f"<Payroll(id={self.id}, period={self.period!r}, total={self.total})>"
