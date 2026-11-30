from flask import current_app, request
from flask_restful import Resource, reqparse

from repositories.json_database import JsonDatabase
from repositories.products import ProductRepository
from utils.auth import token_required


class ProductsResource(Resource):
    method_decorators = [token_required]

    def __init__(self):
        database = JsonDatabase(current_app.config['DATABASE_PATH'])
        self.products = ProductRepository(database)

    def get(self, product_id=None):
        category_filter = request.args.get('category')

        if category_filter:
            return self.products.find_by_category(category_filter)

        if product_id is not None:
            product = self.products.get_by_id(product_id)
            if product is None:
                return {'message': 'Product not found'}, 404
            return product

        return self.products.all()

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')

        product = self.products.add(dict(parser.parse_args()))
        return {'message': 'Product added', 'product': product}, 201
