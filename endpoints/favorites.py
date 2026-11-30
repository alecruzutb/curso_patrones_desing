from flask_restful import reqparse

from endpoints.base import ProtectedResource


def _parse_favorite():
    parser = reqparse.RequestParser()
    parser.add_argument('user_id', type=int, required=True, help='User ID')
    parser.add_argument('product_id', type=int, required=True, help='Product ID')
    return parser.parse_args()


class FavoritesResource(ProtectedResource):
    def get(self):
        return self.service.list(), 200

    def post(self):
        args = _parse_favorite()
        favorite = self.service.add(args['user_id'], args['product_id'])
        return {'message': 'Product added to favorites', 'favorite': favorite}, 201

    def delete(self):
        args = _parse_favorite()
        self.service.remove(args['user_id'], args['product_id'])
        return {'message': 'Product removed from favorites'}, 200
