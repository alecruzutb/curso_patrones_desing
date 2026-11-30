# Análisis y refactorización de la API de catálogo

## 1. Punto de partida

API REST en Flask y Flask-RESTful con autenticación, productos, categorías y favoritos. Los datos se guardan en un archivo JSON. Las líneas citadas corresponden al commit `c2a274a` (código original).

## 2. Problemas identificados

### 2.1 Errores de funcionamiento

| # | Problema | Ubicación original | Efecto |
|---|---|---|---|
| P1 | El login entrega `abcd12345`, pero los endpoints validan `abcd1234` | `auth.py:10`, `products.py:7` | El token del login es rechazado (401) |
| P2 | Crear productos no valida el token | `products.py:42-59` | Cualquiera puede escribir datos |
| P3 | El recurso y la capa de datos agregan el registro a la misma lista | `products.py:57-58`, `categories.py:58-61` | Cada alta se guarda dos veces |
| P4 | El id se calcula con `len(lista) + 1` | `products.py:51`, `categories.py:54` | Ids repetidos después de borrar registros |
| P5 | Favoritos usa `favorites.json`, que no está en el proyecto, y llama a `save_favorites`, que no existe | `favorites.py:12,69` | El alta responde 201 sin guardar; el borrado responde 500 |
| P6 | Se busca un texto dentro de una lista de diccionarios | `categories.py:50` | Se aceptan categorías repetidas |
| P7 | Se compara un nombre con un diccionario | `categories.py:85` | El filtro en memoria no elimina nada |
| P8 | Las rutas con id aceptan métodos que no reciben ese parámetro | `app.py:17,19` | `POST /categories/1` responde 500 |

### 2.2 Code smells y problemas de diseño

| # | Smell / principio | Ubicación original | Descripción |
|---|---|---|---|
| S1 | Código duplicado | los tres recursos | `is_valid_token` definida 3 veces y su verificación copiada 7 veces |
| S2 | Baja cohesión, clase que hace demasiado (SRP) | `database_connection.py` | Una sola clase maneja productos, categorías y favoritos; la escritura se repite 4 veces |
| S3 | Alto acoplamiento (DIP) | `__init__` de cada recurso | Cada recurso construye su acceso a datos con un nombre de archivo fijo |
| S4 | Responsabilidades mezcladas | los tres recursos | HTTP, reglas de negocio y persistencia en los mismos métodos |
| S5 | Errores silenciados | `database_connection.py` | Se usa `print` y la API responde éxito aunque no guarde |
| S6 | Falta de validación | `post` de los recursos | No se revisan nombres vacíos, precios negativos ni productos inexistentes |
| S7 | Valores fijos en el código | `auth.py:9-10`, `app.py:24` | Credenciales, token, rutas relativas y `debug=True` |
| S8 | Código muerto | `app.py:11-13`, imports, `categories.py:44,72` | Lecturas e importaciones sin uso, `print` de depuración |
| S9 | Inconsistencias | `products.py:59` y mensajes | `mensaje` frente a `message`; errores de escritura |
| S10 | Higiene del repositorio | raíz | `__pycache__` versionado; sin dependencias declaradas ni pruebas |

## 3. Soluciones propuestas y aplicadas

| Solución | Tipo | Resuelve | Por qué |
|---|---|---|---|
| Decorador `token_required` en `ProtectedResource` | Decorator (estructural), con la sintaxis de Python | P1, P2, S1 | La autenticación se declara una vez y los recursos protegidos la heredan |
| Un repositorio por colección sobre `JsonDatabase` | Repository (patrón de arquitectura, no GoF) | P3, P4, P5, S2, S5 | Un solo lugar lee y escribe; cambiar de almacenamiento afecta solo esta capa |
| Servicios con las reglas de negocio | Service Layer (arquitectura) | P6, P7, S4, S6 | Los recursos solo traducen HTTP; las reglas no dependen de Flask |
| Dependencias recibidas por constructor | Inyección de dependencias | S3 | Las pruebas usan un archivo temporal |
| `create_app()` | Application Factory (creacional, convención de Flask) | S3, S7 | Ensambla los objetos en un solo punto |
| Un recurso para la colección y otro para el elemento | Separación de responsabilidades | P8 | Los métodos no admitidos responden 405 |
| `Config` con variables de entorno | Configuración externa | S7 | Permite cambiar valores sin editar el código |

### Alternativas descartadas

- **Singleton** para la base de datos: introduce estado global. Basta con crear una instancia en `create_app` e inyectarla.
- **Strategy** o interfaces abstractas para el almacenamiento: solo existe una implementación; se pueden agregar cuando haya una segunda.

### Historial de cambios

```text
b9fbd2f Agregar .gitignore y requirements.txt, dejar de versionar __pycache__
4a6cd93 Centralizar la autenticacion en un decorador, proteger POST /products y unificar el token
14b7954 Separar la persistencia en repositorios y corregir duplicados, ids y favoritos
3892964 Agregar capa de servicios, inyeccion de dependencias, fabrica de la app y validaciones
6302d45 Agregar pruebas automatizadas de la API
(+ un commit final con esta documentación)
```

## 4. Diagramas

### Antes

```mermaid
classDiagram
    direction LR
    class ProductsResource
    class CategoriesResource
    class FavoritesResource
    class AuthenticationResource
    class DatabaseConnection {
        +connect()
        +get_products()
        +add_product()
        +get_categories()
        +add_category()
        +remove_category()
        +get_favorites()
        +add_favorite()
    }
    ProductsResource --> DatabaseConnection : crea
    CategoriesResource --> DatabaseConnection : crea
    FavoritesResource --> DatabaseConnection : crea
```

### Después

```mermaid
classDiagram
    direction TB
    class ProtectedResource
    class ProductResources
    class CategoryResources
    class FavoritesResource
    class ProductService
    class CategoryService
    class FavoriteService
    class JsonRepository
    class EntityRepository
    class ProductRepository
    class CategoryRepository
    class FavoriteRepository
    class JsonDatabase

    ProtectedResource <|-- ProductResources
    ProtectedResource <|-- CategoryResources
    ProtectedResource <|-- FavoritesResource
    ProductResources --> ProductService
    CategoryResources --> CategoryService
    FavoritesResource --> FavoriteService
    ProductService --> ProductRepository
    CategoryService --> CategoryRepository
    FavoriteService --> FavoriteRepository
    FavoriteService --> ProductRepository
    JsonRepository <|-- EntityRepository
    JsonRepository <|-- FavoriteRepository
    EntityRepository <|-- ProductRepository
    EntityRepository <|-- CategoryRepository
    JsonRepository --> JsonDatabase
```

`ProductResources` y `CategoryResources` agrupan en el diagrama el recurso de colección y el de elemento.

### Origen de la doble inserción (P3)

```mermaid
sequenceDiagram
    participant R as ProductsResource
    participant D as DatabaseConnection
    participant L as lista de productos en memoria
    R->>D: get_products()
    D-->>R: referencia a la lista
    R->>L: append(nuevo)
    R->>D: add_product(nuevo)
    D->>L: append(nuevo) otra vez
    D->>D: escribe el archivo con dos copias
```

### Flujo después del cambio

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as token_required
    participant R as ProductListResource
    participant S as ProductService
    participant P as ProductRepository
    participant D as JsonDatabase
    C->>A: POST /products
    A->>R: token válido
    R->>S: create(name, category, price)
    S->>S: validar datos
    S->>P: add(campos)
    P->>D: transaction()
    D-->>P: datos y guardado único
    P-->>S: producto con id nuevo
    S-->>R: producto
    R-->>C: 201
```

## 5. Evidencia

Resultado de las mismas peticiones antes y después. Los guiones usaron un sustituto mínimo de Flask-RESTful (ver sección 7).

**Antes**

```text
login                                                   -> 200 {"token": "abcd12345"}
GET /products con el token del login                    -> 401 {"message": "Unauthorized invalid token"}
GET /products/1                                         -> 200 {"category": "men", "id": 1, "name": "T-Shirt", "price": 20.99}
GET /products?category=KIDS                             -> 200 [{"category": "kids", "id": 5, "name": "Socks", "price": 7.99}, {"category": "kids", "id": 15, "name": "Backpa
GET /categories                                         -> 200 [{"id": 1, "name": "men"}, {"id": 2, "name": "women"}, {"id": 3, "name": "kids"}, {"id": 4, "name": "girls"}]
GET /categories/1                                       -> 200 {"id": 1, "name": "men"}
GET /products sin token                                 -> 401 {"message": "Unauthorized acces token not found"}
POST /products SIN token                                -> 201 {"mensaje": "Product added", "product": {"category": "kids", "id": 25, "name": "x", "price": 1.0}}
   productos antes=24 despues=26 ultimos_ids=[25, 25]
POST /categories 'men' (ya existe)                      -> 201 {"message": "Category added successfully"}
   categorias: ['men', 'women', 'kids', 'girls', 'men', 'men']
POST /categories/1                                      -> 500 null
DELETE /categories body men                             -> 200 {"message": "Category removed successfully"}
Error: json file not found.
Error: something went wrong adding the favorite product
POST /favorites                                         -> 201 {"favorite": {"product_id": 999, "user_id": 1}, "message": "Product added to favorites"}
Error: json file not found.
GET /favorites                                          -> 200 []
Error: json file not found.
DELETE /favorites                                       -> 500 null
POST /auth sin cuerpo JSON                              -> 415 {"message": "Did not attempt to load JSON data because the request Content-Type was not 'application/json'."}
```

**Después**

```text
login                                                   -> 200 {"token": "abcd1234"}
GET /products con el token del login                    -> 200 [{"category": "men", "id": 1, "name": "T-Shirt", "price": 20.99}, {"category": "women", "id": 2, "name": "Dres
GET /products/1                                         -> 200 {"category": "men", "id": 1, "name": "T-Shirt", "price": 20.99}
GET /products?category=KIDS                             -> 200 [{"category": "kids", "id": 5, "name": "Socks", "price": 7.99}, {"category": "kids", "id": 15, "name": "Backpa
GET /categories                                         -> 200 [{"id": 1, "name": "men"}, {"id": 2, "name": "women"}, {"id": 3, "name": "kids"}, {"id": 4, "name": "girls"}]
GET /categories/1                                       -> 200 {"id": 1, "name": "men"}
GET /products sin token                                 -> 401 {"message": "Unauthorized access token not found"}
POST /products SIN token                                -> 401 {"message": "Unauthorized access token not found"}
   productos antes=22 despues=22 ultimos_ids=[21, 23]
POST /categories 'men' (ya existe)                      -> 400 {"message": "Category already exists"}
   categorias: ['men', 'women', 'kids', 'girls']
POST /categories/1                                      -> 405 null
DELETE /categories body men                             -> 200 {"message": "Category removed successfully"}
POST /favorites                                         -> 404 {"message": "Product not found"}
GET /favorites                                          -> 200 []
DELETE /favorites                                       -> 404 {"message": "Favorite not found"}
POST /auth sin cuerpo JSON                              -> 401 {"message": "unauthorized"}
```

En la secuencia "antes", la petición sin token crea dos registros con id 25. En "después" se rechaza con 401 y el archivo no cambia.

## 6. Supuestos y decisiones de diseño

### Cambios visibles para quien usa la API

| Antes | Después | Motivo |
|---|---|---|
| Login devuelve `abcd12345` | Devuelve `abcd1234` | Es el token que los endpoints ya aceptaban |
| `POST /products` abierto | Requiere token | El README original lo marca como obligatorio |
| Respuesta con `mensaje` | `message` | Mismo nombre en toda la API |
| `Unauthorized acces token not found` | `Unauthorized access token not found` | Corrección de escritura |
| Categorías repetidas aceptadas | 400 | La intención del código era impedirlas |
| Favorito de un producto inexistente: 201 | 404 | Evita referencias inválidas |
| Favorito repetido aceptado | 400 | Un producto es favorito una sola vez por usuario |
| Borrar un favorito inexistente | 404 | Igual que en categorías |
| Datos vacíos o precio negativo aceptados | 400 | Validación básica |
| Métodos no admitidos en rutas con id: 500 | 405 | Respuesta HTTP correcta |
| `/products/<id>?category=x` filtraba la lista | Devuelve el producto del id | La ruta con id identifica un solo recurso |
| `debug=True` | Desactivado por defecto | El modo depuración no debe quedar activo |

### Supuestos

- Los favoritos se guardan en `db.json`, que ya tenía la colección `favorites`.
- Los nombres de categoría no distinguen mayúsculas, igual que el filtro de productos.
- No se exige que la categoría de un producto exista: hay productos con `accessories`, que no figura en la lista de categorías.
- Se eliminaron de `db.json` dos registros idénticos (ids 21 y 23) causados por P3. `db_bck.json` no se modificó.

### Limitaciones pendientes

- La autenticación sigue siendo simulada: token fijo y contraseña sin cifrar, con valores por defecto en el código.
- El bloqueo de escritura protege hilos de un mismo proceso, no varios procesos.
- El archivo completo se lee en cada consulta; para más datos convendría una base de datos.
- Borrar una categoría no modifica los productos que la usan, y `user_id` no se valida contra usuarios.
- La documentación de Flask-RESTful anuncia que `reqparse` está previsto para retirarse.

## 7. Verificación

- `tests/test_api.py` tiene 43 casos y todos pasaron.
- El entorno donde se ejecutaron no tenía Flask-RESTful, así que se usó un sustituto mínimo. **Falta confirmar con la librería real** ejecutando `python -m pytest` en el equipo local.
- Capturas por agregar: resultado de pytest, login y una petición con su token, `POST /products` sin token y flujo de favoritos en Insomnia o Postman.

## 8. Autoría y uso de herramientas de IA

Alejandro Cruz, con uso de Claude (Anthropic) para el análisis, la refactorización, las pruebas y la redacción inicial. Revisé los cambios, los ejecuté en mi equipo y puedo explicar las decisiones tomadas.

## 9. Evaluación del par

_Pendiente._ Preguntas sugeridas:

1. ¿Se entiende la responsabilidad de cada capa?
2. ¿Algún patrón sobra o falta?
3. ¿Los cambios de comportamiento están bien justificados?

Comentarios recibidos y ajustes realizados:

## 10. Reflexión personal

_Pendiente._ ¿Qué problema fue más difícil de entender? ¿Qué decisión tomaría distinto? ¿Qué aprendí sobre los patrones usados?
