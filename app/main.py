from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.controllers import api_router
from app.services.exceptions import ServiceError

API_VERSION = "1.0.0"

app = FastAPI(
    title="Vet Clinic API",
    description=(
        "REST API для CRM-системы ветеринарной клиники: владельцы, питомцы, "
        "сотрудники, записи на приём, медицинские карты, склад и зарплата."
    ),
    version=API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Служебные"], summary="Информация о сервисе")
def root() -> dict[str, str]:
    return {
        "service": "Vet Clinic API",
        "version": API_VERSION,
        "docs": "/docs",
        "api_prefix": "/api/v1",
    }


@app.get("/health", tags=["Служебные"], summary="Проверка состояния сервиса")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "Vet Clinic API", "version": API_VERSION}
