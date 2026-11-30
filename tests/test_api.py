import json

import pytest

from app import create_app

AUTH = {'Authorization': 'abcd1234'}
SEED = {
    'products': [{'id': 1, 'name': 'T-Shirt', 'price': 20.99, 'category': 'men'},
                 {'id': 5, 'name': 'Socks', 'price': 7.99, 'category': 'kids'}],
    'categories': [{'id': 1, 'name': 'men'}, {'id': 3, 'name': 'kids'}],
    'favorites': [],
}


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / 'db.json'
    path.write_text(json.dumps(SEED), encoding='utf-8')
    return path


@pytest.fixture
def client(database_path):
    """Cada prueba usa su propia copia de los datos; db.json no se modifica."""
    return create_app({'DATABASE_PATH': str(database_path), 'TESTING': True}).test_client()


def stored(database_path, collection):
    return json.loads(database_path.read_text(encoding='utf-8'))[collection]


def test_login_returns_a_token_that_works(client):
    response = client.post('/auth', json={'username': 'student', 'password': 'desingp'})
    token = response.get_json()['token']
    assert client.get('/products', headers={'Authorization': token}).status_code == 200


@pytest.mark.parametrize('body', [None, [], {'username': 'student', 'password': 'mala'}])
def test_login_rejects_invalid_requests(client, body):
    assert client.post('/auth', json=body).status_code == 401


@pytest.mark.parametrize('method, url', [
    ('get', '/products'), ('post', '/products'), ('get', '/products/1'),
    ('get', '/categories'), ('post', '/categories'), ('delete', '/categories'),
    ('get', '/categories/1'),
    ('get', '/favorites'), ('post', '/favorites'), ('delete', '/favorites'),
])
@pytest.mark.parametrize('headers', [{}, {'Authorization': 'mal'}])
def test_protected_routes_require_valid_token(client, method, url, headers):
    assert getattr(client, method)(url, headers=headers).status_code == 401


def test_get_products(client):
    assert len(client.get('/products', headers=AUTH).get_json()) == 2
    assert client.get('/products/5', headers=AUTH).get_json()['name'] == 'Socks'
    assert client.get('/products/99', headers=AUTH).status_code == 404


def test_filter_products_ignores_case(client):
    products = client.get('/products?category=KIDS', headers=AUTH).get_json()
    assert [p['name'] for p in products] == ['Socks']


def test_create_product_is_saved_once_with_unique_id(client, database_path):
    body = {'name': 'Cap', 'category': 'kids', 'price': 5}
    response = client.post('/products', json=body, headers=AUTH)
    assert response.status_code == 201
    assert response.get_json()['product']['id'] == 6
    assert [p['id'] for p in stored(database_path, 'products')] == [1, 5, 6]


@pytest.mark.parametrize('change', [
    {'name': '  '}, {'category': ''}, {'price': -1}, {'price': 'nan'},
    {'price': 'inf'}, {'price': 'abc'}, {'price': None}, {'name': None},
])
def test_create_product_rejects_invalid_data(client, database_path, change):
    body = {'name': 'Cap', 'category': 'kids', 'price': 5, **change}
    assert client.post('/products', json=body, headers=AUTH).status_code == 400
    assert len(stored(database_path, 'products')) == 2


def test_create_category_once(client, database_path):
    assert client.post('/categories', json={'name': 'girls'}, headers=AUTH).status_code == 201
    assert client.post('/categories', json={'name': 'GIRLS'}, headers=AUTH).status_code == 400
    assert [c['name'] for c in stored(database_path, 'categories')] == ['men', 'kids', 'girls']


def test_delete_category(client, database_path):
    assert client.delete('/categories', json={'name': 'men'}, headers=AUTH).status_code == 200
    assert client.delete('/categories', json={'name': 'men'}, headers=AUTH).status_code == 404
    assert [c['name'] for c in stored(database_path, 'categories')] == ['kids']


@pytest.mark.parametrize('method, url', [
    ('post', '/categories/1'), ('delete', '/categories/1'), ('post', '/products/1'),
])
def test_unsupported_methods_return_405(client, method, url):
    assert getattr(client, method)(url, headers=AUTH).status_code == 405


def test_favorites_flow(client, database_path):
    body = {'user_id': 1, 'product_id': 5}
    assert client.post('/favorites', json=body, headers=AUTH).status_code == 201
    assert client.post('/favorites', json=body, headers=AUTH).status_code == 400
    assert client.get('/favorites', headers=AUTH).get_json() == [body]
    assert stored(database_path, 'favorites') == [body]
    assert client.delete('/favorites', json=body, headers=AUTH).status_code == 200
    assert client.delete('/favorites', json=body, headers=AUTH).status_code == 404
    assert stored(database_path, 'favorites') == []


def test_favorite_requires_existing_product(client):
    body = {'user_id': 1, 'product_id': 99}
    assert client.post('/favorites', json=body, headers=AUTH).status_code == 404


def test_app_fails_at_startup_without_database(tmp_path):
    with pytest.raises(FileNotFoundError):
        create_app({'DATABASE_PATH': str(tmp_path / 'no_existe.json')})
