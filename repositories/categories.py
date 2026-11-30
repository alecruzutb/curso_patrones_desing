from repositories.base import EntityRepository


class CategoryRepository(EntityRepository):
    collection = 'categories'

    def add_unique(self, name):
        wanted = name.lower()
        return self.add({'name': name}, lambda item: item['name'].lower() == wanted)

    def remove_by_name(self, name):
        """Elimina la categoria. Devuelve False si no existia."""
        wanted = name.lower()
        with self.database.transaction() as data:
            items = data.get(self.collection, [])
            remaining = [item for item in items if item['name'].lower() != wanted]
            data[self.collection] = remaining
        return len(remaining) < len(items)
