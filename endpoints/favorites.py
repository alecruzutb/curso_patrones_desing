from flask import current_app
from flask_restful import Resource, reqparse

from repositories.favorites import FavoriteRepository
from repositories.json_database import JsonDatabase
from utils.auth import token_required


class FavoritesResource(Resource):
    method_decorators = [token_required]

    def __init__(self):
        database = JsonDatabase(current_app.config['DATABASE_PATH'])
        self.favorites = FavoriteRepository(database)

    def get(self):
        return self.favorites.all(), 200

    def post(self):
        favorite = self._parse_favorite()
        if not self.favorites.add_unique(favorite):
            return {'message': 'Product already in favorites'}, 400
        return {'message': 'Product added to favorites', 'favorite': favorite}, 201

    def delete(self):
        if not self.favorites.remove(self._parse_favorite()):
            return {'message': 'Favorite not found'}, 404
        return {'message': 'Product removed from favorites'}, 200

    @staticmethod
    def _parse_favorite():
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')
        return dict(parser.parse_args())
