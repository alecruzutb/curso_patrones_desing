class ServiceError(Exception):
    """Error de una regla de negocio. status_code indica la respuesta HTTP."""

    status_code = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(ServiceError):
    status_code = 400


class DuplicateError(ServiceError):
    status_code = 400


class NotFoundError(ServiceError):
    status_code = 404
