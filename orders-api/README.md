# Orders API REST

API REST para gestión de pedidos — SENA ADSO · Actividad 1

## Stack
- **Python 3.11+**
- **FastAPI** — framework web con soporte nativo para OpenAPI/Swagger
- **Uvicorn** — servidor ASGI de alto rendimiento
- **Pydantic v2** — validación de datos y esquemas

## Estructura del proyecto

```
orders-api/
├── main.py            # Punto de entrada, configuración CORS y routers
├── database.py        # Base de datos en memoria + datos semilla (10 orders del JSON)
├── schemas.py         # Modelos Pydantic (request/response)
├── routers/
│   ├── health.py      # GET /api/v1/health
│   ├── orders.py      # CRUD completo de orders + items
│   ├── products.py    # CRUD completo de products
│   ├── customers.py   # CRUD de customers
│   └── suppliers.py   # CRUD de suppliers
├── requirements.txt
└── README.md
```

## Instalación y ejecución local

```bash
# 1. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd orders-api

# 2. Crear y activar ambiente virtual
python -m venv env
source env/bin/activate        # Linux / macOS
env\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar el servidor
uvicorn main:app --reload --port 8000
```

La API queda disponible en: `http://localhost:8000`

## Documentación

| URL | Descripción |
|-----|-------------|
| `http://localhost:8000/api/v1/docs` | Swagger UI interactivo |
| `http://localhost:8000/api/v1/redoc` | ReDoc |
| `http://localhost:8000/api/v1/openapi.json` | Especificación OpenAPI JSON |

## Endpoints obligatorios

### Health
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/health` | Estado del servicio |

### Orders
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/orders` | Listar con paginación y filtros |
| GET | `/api/v1/orders/{orderId}` | Detalle con cliente e items |
| POST | `/api/v1/orders` | Crear pedido |
| PUT | `/api/v1/orders/{orderId}` | Reemplazar pedido completo |
| PATCH | `/api/v1/orders/{orderId}` | Actualizar parcialmente |
| DELETE | `/api/v1/orders/{orderId}` | Eliminar pedido |
| GET | `/api/v1/orders/{orderId}/items` | Listar items |
| POST | `/api/v1/orders/{orderId}/items` | Agregar item |
| PATCH | `/api/v1/orders/{orderId}/items/{itemId}` | Actualizar item |
| DELETE | `/api/v1/orders/{orderId}/items/{itemId}` | Eliminar item |

### Products
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/products` | Listar con filtros |
| GET | `/api/v1/products/{productId}` | Detalle con proveedor |
| POST | `/api/v1/products` | Crear producto |
| PUT | `/api/v1/products/{productId}` | Reemplazar producto |
| PATCH | `/api/v1/products/{productId}` | Actualizar parcialmente |
| DELETE | `/api/v1/products/{productId}` | Eliminar (409 si tiene items) |

### Customers (complementario)
| Método | Endpoint |
|--------|----------|
| GET | `/api/v1/customers` |
| GET | `/api/v1/customers/{customerId}` |
| GET | `/api/v1/customers/{customerId}/orders` |
| POST | `/api/v1/customers` |
| PATCH | `/api/v1/customers/{customerId}` |

### Suppliers (complementario)
| Método | Endpoint |
|--------|----------|
| GET | `/api/v1/suppliers` |
| GET | `/api/v1/suppliers/{supplierId}` |
| GET | `/api/v1/suppliers/{supplierId}/products` |
| POST | `/api/v1/suppliers` |
| PATCH | `/api/v1/suppliers/{supplierId}` |

## Ejemplos de uso

### Crear un pedido
```bash
curl -X POST http://localhost:8000/api/v1/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customerId": 1,
    "items": [
      {"productId": 1, "quantity": 2},
      {"productId": 3, "quantity": 1}
    ]
  }'
```

### Listar pedidos con paginación y filtro
```bash
curl "http://localhost:8000/api/v1/orders?page=1&limit=10&customerId=1"
```

### Actualizar cantidad de un item
```bash
curl -X PATCH http://localhost:8000/api/v1/orders/1/items/2 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 5}'
```

### Actualizar precio de un producto
```bash
curl -X PATCH http://localhost:8000/api/v1/products/4 \
  -H "Content-Type: application/json" \
  -d '{"unitPrice": 19.50, "isDiscontinued": false}'
```

## Reglas de negocio
- El `totalAmount` de cada pedido se recalcula automáticamente al agregar, modificar o eliminar un item.
- Al crear un pedido se valida que el `customerId` y todos los `productId` existan; de lo contrario se retorna 404.
- Un producto no puede eliminarse si está en pedidos activos (retorna 409 Conflict).
- Todas las rutas están versionadas bajo `/api/v1`.
- Códigos de error consistentes: 400, 404, 409, 500.

## Git y versionamiento

```bash
# Inicializar Gitflow
git init
git checkout -b develop

# Rama de feature
git checkout -b feature/api-orders

# Commit semántico
git commit -m "feat: implementar CRUD completo de orders e items"

# Merge a develop y tag de versión
git checkout develop
git merge feature/api-orders
git tag v1.0.0
git push origin develop --tags
```

## Versión
`v1.0.0` — Primera versión estable con todos los endpoints obligatorios implementados.
