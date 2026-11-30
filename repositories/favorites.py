from repositories.base import JsonRepository


class FavoriteRepository(JsonRepository):
    collection = 'favorites'

    def add_unique(self, favorite):
        """Guarda el favorito. Devuelve False si ya existia."""
        with self.database.transaction() as data:
            items = data.setdefault(self.collection, [])
            if favorite in items:
                return False
            items.append(favorite)
        return True

    def remove(self, favorite):
        """Elimina el favorito. Devuelve False si no existia."""
        with self.database.transaction() as data:
            items = data.get(self.collection, [])
            remaining = [item for item in items if item != favorite]
            data[self.collection] = remaining
        return len(remaining) < len(items)
