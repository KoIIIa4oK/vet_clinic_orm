from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services import EmployeeService

router = APIRouter(prefix="/employees", tags=["Сотрудники"])


@router.get("", response_model=list[EmployeeRead], summary="Список сотрудников")
def list_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: str | None = Query(
        None, description="Поиск по ФИО, должности или специализации"
    ),
    db: Session = Depends(get_db),
):
    return EmployeeService(db).list_employees(
        skip=skip, limit=limit, search=search
    )


@router.post(
    "",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    summary="Принять сотрудника",
)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    return EmployeeService(db).create_employee(payload)


@router.get(
    "/{employee_id}", response_model=EmployeeRead, summary="Получить сотрудника"
)
def get_employee(employee_id: int = Path(gt=0), db: Session = Depends(get_db)):
    return EmployeeService(db).get_employee(employee_id)


@router.patch(
    "/{employee_id}", response_model=EmployeeRead, summary="Обновить сотрудника"
)
def update_employee(
    payload: EmployeeUpdate,
    employee_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return EmployeeService(db).update_employee(employee_id, payload)


@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить сотрудника",
)
def delete_employee(
    employee_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    EmployeeService(db).delete_employee(employee_id)
