from flask import current_app
from flask_restful import Resource, reqparse

from repositories.categories import CategoryRepository
from repositories.json_database import JsonDatabase
from utils.auth import token_required


class CategoriesResource(Resource):
    method_decorators = [token_required]

    def __init__(self):
        database = JsonDatabase(current_app.config['DATABASE_PATH'])
        self.categories = CategoryRepository(database)

    def get(self, category_id=None):
        if category_id is not None:
            category = self.categories.get_by_id(category_id)
            if category is None:
                return {'message': 'Category not found'}, 404
            return category

        return self.categories.all()

    def post(self):
        name = self._parse_name()
        if not name:
            return {'message': 'Category name is required'}, 400
        if self.categories.add_unique(name) is None:
            return {'message': 'Category already exists'}, 400
        return {'message': 'Category added successfully'}, 201

    def delete(self):
        name = self._parse_name()
        if not name:
            return {'message': 'Category name is required'}, 400
        if not self.categories.remove_by_name(name):
            return {'message': 'Category not found'}, 404
        return {'message': 'Category removed successfully'}, 200

    @staticmethod
    def _parse_name():
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the category')
        return parser.parse_args()['name']
