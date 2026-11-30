from services.errors import DuplicateError, NotFoundError


class FavoriteService:
    def __init__(self, favorites, products):
        self.favorites = favorites
        self.products = products

    def list(self):
        return self.favorites.all()

    def add(self, user_id, product_id):
        if self.products.get_by_id(product_id) is None:
            raise NotFoundError('Product not found')
        favorite = {'user_id': user_id, 'product_id': product_id}
        if not self.favorites.add_unique(favorite):
            raise DuplicateError('Product already in favorites')
        return favorite

    def remove(self, user_id, product_id):
        favorite = {'user_id': user_id, 'product_id': product_id}
        if not self.favorites.remove(favorite):
            raise NotFoundError('Favorite not found')
