"""
Base de datos en memoria usando el JSON de la colección Orders.
"""

# ── Proveedores ──────────────────────────────────────────────────────────────
suppliers_db: dict = {}

# ── Productos ────────────────────────────────────────────────────────────────
products_db: dict = {}

# ── Clientes ─────────────────────────────────────────────────────────────────
customers_db: dict = {}

# ── Pedidos ──────────────────────────────────────────────────────────────────
orders_db: dict = {}

# ── Items ────────────────────────────────────────────────────────────────────
order_items_db: dict = {}

# Contadores de ID para nuevos registros
counters = {
    "supplier": 0,
    "product": 0,
    "customer": 0,
    "order": 0,
    "item": 0,
}


def init_db():
    """Carga los datos semilla del archivo Orders.pdf (JSON)."""

    # ── Suppliers ─────────────────────────────────────────────────────────────
    raw_suppliers = [
        {"id": 1, "companyName": "Andes Coffee Export", "contactName": "Laura Méndez",
         "contactTitle": "Sales Manager", "city": "Medellín", "country": "Colombia",
         "phone": "+57 604 555 1200", "fax": None},
        {"id": 2, "companyName": "Cacao del Pacífico", "contactName": "Andrés Salazar",
         "contactTitle": "Account Executive", "city": "Cali", "country": "Colombia",
         "phone": "+57 602 555 8821", "fax": None},
        {"id": 3, "companyName": "Mediterranean Foods Ltd.", "contactName": "Elena Rossi",
         "contactTitle": "Export Director", "city": "Barcelona", "country": "España",
         "phone": "+34 93 555 7821", "fax": "+34 93 555 7822"},
        {"id": 4, "companyName": "Altiplano Grains", "contactName": "Sofía Quispe",
         "contactTitle": "Operations Lead", "city": "Puno", "country": "Perú",
         "phone": "+51 51 555 3300", "fax": None},
        {"id": 5, "companyName": "Sabores Andinos", "contactName": "Paula Rojas",
         "contactTitle": "Commercial Manager", "city": "Bogotá", "country": "Colombia",
         "phone": "+57 601 555 7610", "fax": None},
        {"id": 6, "companyName": "Asia Tea Traders", "contactName": "Kenji Nakamura",
         "contactTitle": "Regional Sales Director", "city": "Tokyo", "country": "Japón",
         "phone": "+81 3 5555 9080", "fax": "+81 3 5555 9081"},
        {"id": 7, "companyName": "La Mancha Dairy Co.", "contactName": "Javier Martín",
         "contactTitle": "Sales Representative", "city": "Toledo", "country": "España",
         "phone": "+34 925 555 210", "fax": None},
        {"id": 8, "companyName": "Fuego Maya Foods", "contactName": "Ricardo Castillo",
         "contactTitle": "Founder", "city": "Mérida", "country": "México",
         "phone": "+52 999 555 4400", "fax": None},
        {"id": 9, "companyName": "Pampa Dulce S.A.", "contactName": "Martín Acosta",
         "contactTitle": "Key Account Manager", "city": "Buenos Aires", "country": "Argentina",
         "phone": "+54 11 5555 1930", "fax": None},
        {"id": 10, "companyName": "Iberian Select Foods", "contactName": "Clara Domínguez",
         "contactTitle": "International Sales", "city": "Madrid", "country": "España",
         "phone": "+34 91 555 6540", "fax": "+34 91 555 6541"},
    ]
    for s in raw_suppliers:
        suppliers_db[s["id"]] = s
    counters["supplier"] = max(s["id"] for s in raw_suppliers)

    # ── Products ──────────────────────────────────────────────────────────────
    raw_products = [
        {"id": 1, "productName": "Café Colombiano Premium", "supplierId": 1,
         "unitPrice": 24.90, "package": "Caja x 500g", "isDiscontinued": False},
        {"id": 2, "productName": "Chocolate Orgánico 70%", "supplierId": 2,
         "unitPrice": 40.00, "package": "Caja x 12 unidades", "isDiscontinued": False},
        {"id": 3, "productName": "Aceite de Oliva Extra Virgen", "supplierId": 3,
         "unitPrice": 28.50, "package": "Botella 750ml", "isDiscontinued": False},
        {"id": 4, "productName": "Quinua Blanca Orgánica", "supplierId": 4,
         "unitPrice": 18.00, "package": "Bolsa x 1kg", "isDiscontinued": False},
        {"id": 5, "productName": "Mermelada de Mora", "supplierId": 5,
         "unitPrice": 22.00, "package": "Frasco 250g", "isDiscontinued": False},
        {"id": 6, "productName": "Té Verde Sencha", "supplierId": 6,
         "unitPrice": 12.00, "package": "Caja x 20 sobres", "isDiscontinued": False},
        {"id": 7, "productName": "Queso Manchego Curado", "supplierId": 7,
         "unitPrice": 35.00, "package": "Pieza 500g", "isDiscontinued": False},
        {"id": 8, "productName": "Salsa Picante Artesanal", "supplierId": 8,
         "unitPrice": 9.90, "package": "Botella 150ml", "isDiscontinued": False},
        {"id": 9, "productName": "Dulce de Leche Clásico", "supplierId": 9,
         "unitPrice": 16.00, "package": "Frasco 400g", "isDiscontinued": False},
        {"id": 10, "productName": "Jamón Serrano Reserva", "supplierId": 10,
         "unitPrice": 45.00, "package": "Paquete 250g", "isDiscontinued": False},
    ]
    for p in raw_products:
        products_db[p["id"]] = p
    counters["product"] = max(p["id"] for p in raw_products)

    # ── Customers ─────────────────────────────────────────────────────────────
    raw_customers = [
        {"id": 1, "firstName": "Carlos", "lastName": "Ramírez", "city": "Bogotá",
         "country": "Colombia", "phone": "+57 300 123 4567"},
        {"id": 2, "firstName": "María", "lastName": "González", "city": "Quito",
         "country": "Ecuador", "phone": "+593 99 222 3344"},
        {"id": 3, "firstName": "Diego", "lastName": "Fernández", "city": "Lima",
         "country": "Perú", "phone": "+51 987 654 321"},
        {"id": 4, "firstName": "Ana", "lastName": "Torres", "city": "Santiago",
         "country": "Chile", "phone": "+56 9 8765 4321"},
        {"id": 5, "firstName": "Lucía", "lastName": "Morales", "city": "Ciudad de México",
         "country": "México", "phone": "+52 55 1234 5678"},
        {"id": 6, "firstName": "Jorge", "lastName": "Pineda", "city": "San José",
         "country": "Costa Rica", "phone": "+506 8888 1122"},
        {"id": 7, "firstName": "Valentina", "lastName": "Herrera", "city": "Montevideo",
         "country": "Uruguay", "phone": "+598 91 234 567"},
        {"id": 8, "firstName": "Pedro", "lastName": "Castillo", "city": "Panamá",
         "country": "Panamá", "phone": "+507 6000 7788"},
        {"id": 9, "firstName": "Camila", "lastName": "Silva", "city": "São Paulo",
         "country": "Brasil", "phone": "+55 11 99999 2233"},
        {"id": 10, "firstName": "Santiago", "lastName": "Vega", "city": "Buenos Aires",
         "country": "Argentina", "phone": "+54 9 11 2345 6789"},
    ]
    for c in raw_customers:
        customers_db[c["id"]] = c
    counters["customer"] = max(c["id"] for c in raw_customers)

    # ── Orders & Items ────────────────────────────────────────────────────────
    raw_orders = [
        {"id": 1, "orderNumber": "ORD-1001", "orderDate": "2026-04-01T10:15:00",
         "totalAmount": 129.80, "customerId": 1,
         "items": [
             {"id": 1, "productId": 1, "unitPrice": 24.90, "quantity": 2},
             {"id": 2, "productId": 2, "unitPrice": 40.00, "quantity": 2},
         ]},
        {"id": 2, "orderNumber": "ORD-1002", "orderDate": "2026-04-02T14:30:00",
         "totalAmount": 85.50, "customerId": 2,
         "items": [
             {"id": 3, "productId": 3, "unitPrice": 28.50, "quantity": 3},
         ]},
        {"id": 3, "orderNumber": "ORD-1003", "orderDate": "2026-04-03T09:45:00",
         "totalAmount": 156.00, "customerId": 3,
         "items": [
             {"id": 4, "productId": 4, "unitPrice": 18.00, "quantity": 5},
             {"id": 5, "productId": 5, "unitPrice": 22.00, "quantity": 3},
         ]},
        {"id": 4, "orderNumber": "ORD-1004", "orderDate": "2026-04-04T16:20:00",
         "totalAmount": 72.00, "customerId": 4,
         "items": [
             {"id": 6, "productId": 6, "unitPrice": 12.00, "quantity": 6},
         ]},
        {"id": 5, "orderNumber": "ORD-1005", "orderDate": "2026-04-05T11:10:00",
         "totalAmount": 210.00, "customerId": 5,
         "items": [
             {"id": 7, "productId": 7, "unitPrice": 35.00, "quantity": 6},
         ]},
        {"id": 6, "orderNumber": "ORD-1006", "orderDate": "2026-04-06T13:05:00",
         "totalAmount": 98.70, "customerId": 6,
         "items": [
             {"id": 8, "productId": 8, "unitPrice": 9.90, "quantity": 10},
         ]},
        {"id": 7, "orderNumber": "ORD-1007", "orderDate": "2026-04-07T08:55:00",
         "totalAmount": 64.00, "customerId": 7,
         "items": [
             {"id": 9, "productId": 9, "unitPrice": 16.00, "quantity": 4},
         ]},
        {"id": 8, "orderNumber": "ORD-1008", "orderDate": "2026-04-08T15:40:00",
         "totalAmount": 180.00, "customerId": 8,
         "items": [
             {"id": 10, "productId": 10, "unitPrice": 45.00, "quantity": 4},
         ]},
        {"id": 9, "orderNumber": "ORD-1009", "orderDate": "2026-04-09T12:25:00",
         "totalAmount": 54.00, "customerId": 9,
         "items": [
             {"id": 11, "productId": 4, "unitPrice": 18.00, "quantity": 3},
         ]},
        {"id": 10, "orderNumber": "ORD-1010", "orderDate": "2026-04-10T17:00:00",
         "totalAmount": 119.60, "customerId": 10,
         "items": [
             {"id": 12, "productId": 1, "unitPrice": 24.90, "quantity": 4},
             {"id": 13, "productId": 8, "unitPrice": 9.90, "quantity": 2},
         ]},
    ]

    all_item_ids = []
    for o in raw_orders:
        items = o.pop("items")
        orders_db[o["id"]] = o
        for item in items:
            item["orderId"] = o["id"]
            order_items_db[item["id"]] = item
            all_item_ids.append(item["id"])

    counters["order"] = max(o["id"] for o in raw_orders)
    counters["item"] = max(all_item_ids)


def next_id(entity: str) -> int:
    counters[entity] += 1
    return counters[entity]


def recalculate_total(order_id: int):
    items = [i for i in order_items_db.values() if i["orderId"] == order_id]
    total = sum(round(i["unitPrice"] * i["quantity"], 2) for i in items)
    orders_db[order_id]["totalAmount"] = round(total, 2)
