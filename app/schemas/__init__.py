from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentStatusUpdate,
    AppointmentUpdate,
)
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.schemas.medical_record import (
    MedicalRecordCreate,
    MedicalRecordRead,
    MedicalRecordUpdate,
)
from app.schemas.owner import OwnerCreate, OwnerRead, OwnerUpdate
from app.schemas.payroll import PayrollCreate, PayrollRead, PayrollUpdate
from app.schemas.pet import PetCreate, PetRead, PetUpdate
from app.schemas.supply import (
    SupplyCreate,
    SupplyMovementCreate,
    SupplyMovementRead,
    SupplyRead,
    SupplyUpdate,
)

__all__ = [
    "AppointmentCreate",
    "AppointmentRead",
    "AppointmentStatusUpdate",
    "AppointmentUpdate",
    "EmployeeCreate",
    "EmployeeRead",
    "EmployeeUpdate",
    "MedicalRecordCreate",
    "MedicalRecordRead",
    "MedicalRecordUpdate",
    "OwnerCreate",
    "OwnerRead",
    "OwnerUpdate",
    "PayrollCreate",
    "PayrollRead",
    "PayrollUpdate",
    "PetCreate",
    "PetRead",
    "PetUpdate",
    "SupplyCreate",
    "SupplyMovementCreate",
    "SupplyMovementRead",
    "SupplyRead",
    "SupplyUpdate",
]
