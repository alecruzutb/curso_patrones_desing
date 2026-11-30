import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    """Configuracion de la API. Cada valor se puede cambiar con variables de entorno."""

    DATABASE_PATH = os.getenv('DATABASE_PATH', os.path.join(BASE_DIR, 'db.json'))
    API_USERNAME = os.getenv('API_USERNAME', 'student')
    API_PASSWORD = os.getenv('API_PASSWORD', 'desingp')
    API_TOKEN = os.getenv('API_TOKEN', 'abcd1234')
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
