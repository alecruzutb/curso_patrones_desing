from flask import request
from flask_restful import reqparse

from endpoints.base import ProtectedResource


class ProductListResource(ProtectedResource):
    def get(self):
        return self.service.list(request.args.get('category'))

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')

        product = self.service.create(**parser.parse_args())
        return {'message': 'Product added', 'product': product}, 201


class ProductResource(ProtectedResource):
    def get(self, product_id):
        return self.service.get(product_id)
