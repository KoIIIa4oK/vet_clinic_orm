from fastapi import APIRouter

from app.controllers import (
    appointments,
    employees,
    medical_records,
    owners,
    payrolls,
    pets,
    supplies,
)

api_router = APIRouter()
api_router.include_router(owners.router)
api_router.include_router(pets.router)
api_router.include_router(employees.router)
api_router.include_router(appointments.router)
api_router.include_router(medical_records.router)
api_router.include_router(supplies.router)
api_router.include_router(payrolls.router)
