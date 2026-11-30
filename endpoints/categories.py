from flask_restful import reqparse

from endpoints.base import ProtectedResource


def _parse_name():
    parser = reqparse.RequestParser()
    parser.add_argument('name', type=str, required=True, help='Name of the category')
    return parser.parse_args()['name']


class CategoryListResource(ProtectedResource):
    def get(self):
        return self.service.list()

    def post(self):
        self.service.create(_parse_name())
        return {'message': 'Category added successfully'}, 201

    def delete(self):
        self.service.delete(_parse_name())
        return {'message': 'Category removed successfully'}, 200


class CategoryResource(ProtectedResource):
    def get(self, category_id):
        return self.service.get(category_id)
