class JsonRepository:
    """Operaciones comunes sobre una coleccion del archivo JSON."""

    collection = None

    def __init__(self, database):
        self.database = database

    def all(self):
        return self.database.read().get(self.collection, [])


class EntityRepository(JsonRepository):
    """Repositorio para registros identificados por 'id'."""

    def get_by_id(self, entity_id):
        return next((item for item in self.all() if item['id'] == entity_id), None)

    def add(self, fields, is_duplicate=None):
        """Guarda un registro nuevo. Devuelve None si is_duplicate encuentra uno igual."""
        with self.database.transaction() as data:
            items = data.setdefault(self.collection, [])
            if is_duplicate and any(is_duplicate(item) for item in items):
                return None
            next_id = max((item['id'] for item in items), default=0) + 1
            entity = {'id': next_id, **fields}
            items.append(entity)
        return entity
