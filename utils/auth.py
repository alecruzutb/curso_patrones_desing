from functools import wraps

from flask import current_app, request


def token_required(handler):
    """Decorador: solo ejecuta el endpoint si la peticion trae un token valido."""

    @wraps(handler)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return {'message': 'Unauthorized access token not found'}, 401
        if token != current_app.config['API_TOKEN']:
            return {'message': 'Unauthorized invalid token'}, 401
        return handler(*args, **kwargs)

    return wrapper
