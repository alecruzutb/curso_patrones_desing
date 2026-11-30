from functools import wraps

from flask_restful import Resource

from services.errors import ServiceError
from utils.auth import token_required


def handle_service_errors(handler):
    """Decorador: traduce los errores del servicio a respuestas HTTP."""

    @wraps(handler)
    def wrapper(*args, **kwargs):
        try:
            return handler(*args, **kwargs)
        except ServiceError as error:
            return {'message': error.message}, error.status_code

    return wrapper


class ProtectedResource(Resource):
    """Base de los recursos que exigen token. Reciben su servicio desde fuera."""

    # El ultimo decorador de la lista es el primero en ejecutarse: se valida el token antes.
    method_decorators = [handle_service_errors, token_required]

    def __init__(self, service):
        self.service = service
