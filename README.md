# API de catálogo

API REST sencilla (Flask + Flask-RESTful) para productos, categorías y favoritos, con datos en `db.json`. El análisis y la refactorización están descritos en [REFLECTION.md](REFLECTION.md).

## Cómo ejecutar

```bash
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
# source venv/bin/activate        # Linux / macOS
pip install -r requirements.txt
python app.py
```

La API queda en `http://127.0.0.1:5000`.

## Pruebas

```bash
python -m pytest
```

## Configuración (opcional)

| Variable | Valor por defecto |
|---|---|
| `DATABASE_PATH` | `db.json` del proyecto |
| `API_USERNAME` | `student` |
| `API_PASSWORD` | `desingp` |
| `API_TOKEN` | `abcd1234` |
| `FLASK_DEBUG` | `0` (use `1` para depurar) |

## Endpoints

Todos, excepto `/auth`, requieren el encabezado `Authorization: <token>`. Los cuerpos se envían en JSON.

| Método | Ruta | Cuerpo | Respuestas |
|---|---|---|---|
| POST | `/auth` | `{"username": "...", "password": "..."}` | 200, 401 |
| GET | `/products` | | 200 |
| GET | `/products?category=nombre` | | 200 |
| GET | `/products/<id>` | | 200, 404 |
| POST | `/products` | `{"name": "...", "category": "...", "price": 9}` | 201, 400 |
| GET | `/categories` | | 200 |
| GET | `/categories/<id>` | | 200, 404 |
| POST | `/categories` | `{"name": "..."}` | 201, 400 |
| DELETE | `/categories` | `{"name": "..."}` | 200, 400, 404 |
| GET | `/favorites` | | 200 |
| POST | `/favorites` | `{"user_id": 1, "product_id": 1}` | 201, 400, 404 |
| DELETE | `/favorites` | `{"user_id": 1, "product_id": 1}` | 200, 400, 404 |
