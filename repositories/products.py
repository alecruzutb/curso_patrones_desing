from repositories.base import EntityRepository


class ProductRepository(EntityRepository):
    collection = 'products'

    def find_by_category(self, category):
        wanted = category.lower()
        return [product for product in self.all() if product['category'].lower() == wanted]
