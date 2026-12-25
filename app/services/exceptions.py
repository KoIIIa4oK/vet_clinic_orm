class ServiceError(Exception):
    """Базовая ошибка бизнес-логики, которую контроллеры превращают в HTTP-ответ."""

    status_code = 400

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class NotFoundError(ServiceError):
    status_code = 404


class ConflictError(ServiceError):
    status_code = 409


class BusinessRuleError(ServiceError):
    status_code = 400
