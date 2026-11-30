from flask import Flask
from flask_restful import Api

from config import Config
from endpoints.auth import AuthenticationResource
from endpoints.categories import CategoryListResource, CategoryResource
from endpoints.favorites import FavoritesResource
from endpoints.products import ProductListResource, ProductResource
from repositories.categories import CategoryRepository
from repositories.favorites import FavoriteRepository
from repositories.json_database import JsonDatabase
from repositories.products import ProductRepository
from services.categories import CategoryService
from services.favorites import FavoriteService
from services.products import ProductService


def create_app(overrides=None):
    """Construye la aplicacion y conecta repositorios, servicios y recursos."""
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})

    database = JsonDatabase(app.config['DATABASE_PATH'])
    database.read()  # Falla al arrancar si el archivo no existe o no es JSON valido.

    products = ProductRepository(database)
    categories = CategoryRepository(database)
    favorites = FavoriteRepository(database)

    register_resources(
        Api(app),
        product_service=ProductService(products),
        category_service=CategoryService(categories),
        favorite_service=FavoriteService(favorites, products),
    )
    return app


def register_resources(api, product_service, category_service, favorite_service):
    def add(resource, url, service):
        api.add_resource(resource, url, resource_class_kwargs={'service': service})

    api.add_resource(AuthenticationResource, '/auth')
    add(ProductListResource, '/products', product_service)
    add(ProductResource, '/products/<int:product_id>', product_service)
    add(CategoryListResource, '/categories', category_service)
    add(CategoryResource, '/categories/<int:category_id>', category_service)
    add(FavoritesResource, '/favorites', favorite_service)


app = create_app()

if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'])
