import math

from services.errors import NotFoundError, ValidationError
from services.validators import required_text


class ProductService:
    def __init__(self, products):
        self.products = products

    def list(self, category=None):
        if category:
            return self.products.find_by_category(category)
        return self.products.all()

    def get(self, product_id):
        product = self.products.get_by_id(product_id)
        if product is None:
            raise NotFoundError('Product not found')
        return product

    def create(self, name, category, price):
        if price is None or not math.isfinite(price) or price < 0:
            raise ValidationError('Price must be a number greater than or equal to 0')
        return self.products.add({
            'name': required_text(name, 'Product name is required'),
            'category': required_text(category, 'Product category is required'),
            'price': price,
        })
