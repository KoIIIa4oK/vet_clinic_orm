from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.payroll import PayrollCreate, PayrollRead, PayrollUpdate
from app.services import PayrollService

router = APIRouter(prefix="/payrolls", tags=["Зарплата"])


@router.get("", response_model=list[PayrollRead], summary="Список расчётов зарплаты")
def list_payrolls(
    employee_id: int | None = Query(None, gt=0),
    period: str | None = Query(None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return PayrollService(db).list_payrolls(
        employee_id=employee_id, period=period, skip=skip, limit=limit
    )


@router.post(
    "",
    response_model=PayrollRead,
    status_code=status.HTTP_201_CREATED,
    summary="Рассчитать зарплату за период",
    description=(
        "Итоговая сумма рассчитывается как оклад + премия − удержание. "
        "Если оклад не передан, берётся оклад сотрудника. Повторный расчёт "
        "за тот же период для сотрудника запрещён."
    ),
)
def create_payroll(payload: PayrollCreate, db: Session = Depends(get_db)):
    return PayrollService(db).create_payroll(payload)


@router.get("/{payroll_id}", response_model=PayrollRead, summary="Получить расчёт")
def get_payroll(payroll_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return PayrollService(db).get_payroll(payroll_id)


@router.patch(
    "/{payroll_id}", response_model=PayrollRead, summary="Изменить расчёт"
)
def update_payroll(
    payload: PayrollUpdate,
    payroll_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return PayrollService(db).update_payroll(payroll_id, payload)


@router.post(
    "/{payroll_id}/pay",
    response_model=PayrollRead,
    summary="Отметить зарплату выплаченной",
)
def pay_payroll(payroll_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return PayrollService(db).pay_payroll(payroll_id)


@router.delete(
    "/{payroll_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить расчёт",
)
def delete_payroll(
    payroll_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    PayrollService(db).delete_payroll(payroll_id)
