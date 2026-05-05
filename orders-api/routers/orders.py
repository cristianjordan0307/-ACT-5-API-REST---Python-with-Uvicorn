from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
import math

from database import (
    orders_db, order_items_db, customers_db, products_db, suppliers_db,
    next_id, recalculate_total
)
from schemas import (
    OrderOut, OrderCreate, OrderPut, OrderPatch,
    OrderItemOut, OrderItemCreate, OrderItemPatch,
    PaginatedOrders, ProductOut, CustomerOut, SupplierOut
)

router = APIRouter(tags=["Orders"])


# ── Helpers ───────────────────────────────────────────────────────────────────
def _build_product(product_id: int) -> Optional[ProductOut]:
    p = products_db.get(product_id)
    if not p:
        return None
    supplier = suppliers_db.get(p["supplierId"])
    return ProductOut(**p, supplier=SupplierOut(**supplier) if supplier else None)


def _build_item(item: dict) -> OrderItemOut:
    product = _build_product(item["productId"])
    return OrderItemOut(**item, product=product)


def _build_order(order: dict, include_items: bool = True) -> OrderOut:
    customer_data = customers_db.get(order["customerId"])
    customer = CustomerOut(**customer_data) if customer_data else None

    items = None
    if include_items:
        raw_items = [i for i in order_items_db.values() if i["orderId"] == order["id"]]
        items = [_build_item(i) for i in raw_items]

    return OrderOut(**order, customer=customer, items=items)


def _generate_order_number() -> str:
    existing = [o["orderNumber"] for o in orders_db.values()]
    nums = [int(n.split("-")[1]) for n in existing if n.startswith("ORD-")]
    next_num = max(nums) + 1 if nums else 1001
    return f"ORD-{next_num}"


# ── GET /orders ───────────────────────────────────────────────────────────────
@router.get("/orders", response_model=PaginatedOrders, summary="Listar pedidos con paginación")
def list_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    customerId: Optional[int] = None,
    dateFrom: Optional[str] = None,
    dateTo: Optional[str] = None,
    sort: Optional[str] = Query(None, description="Campo de ordenamiento. Ej: orderDate, -totalAmount"),
):
    orders = list(orders_db.values())

    # Filtros
    if customerId:
        orders = [o for o in orders if o["customerId"] == customerId]
    if dateFrom:
        orders = [o for o in orders if o["orderDate"] >= dateFrom]
    if dateTo:
        orders = [o for o in orders if o["orderDate"] <= dateTo]

    # Ordenamiento
    if sort:
        desc = sort.startswith("-")
        field = sort.lstrip("-")
        valid_fields = {"orderDate", "totalAmount", "orderNumber", "id"}
        if field not in valid_fields:
            raise HTTPException(status_code=400, detail=f"Campo de ordenamiento inválido: {field}")
        orders.sort(key=lambda o: o.get(field, ""), reverse=desc)

    total = len(orders)
    total_pages = math.ceil(total / limit) if total else 1
    start = (page - 1) * limit
    end = start + limit
    paginated = orders[start:end]

    return PaginatedOrders(
        data=[_build_order(o) for o in paginated],
        page=page,
        limit=limit,
        total=total,
        totalPages=total_pages,
    )


# ── GET /orders/{orderId} ─────────────────────────────────────────────────────
@router.get("/orders/{orderId}", response_model=OrderOut, summary="Consultar detalle de un pedido")
def get_order(orderId: int):
    order = orders_db.get(orderId)
    if not order:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    return _build_order(order)


# ── POST /orders ──────────────────────────────────────────────────────────────
@router.post("/orders", response_model=OrderOut, status_code=201, summary="Crear un pedido")
def create_order(body: OrderCreate):
    # Validar cliente
    if body.customerId not in customers_db:
        raise HTTPException(status_code=404, detail=f"Cliente {body.customerId} no encontrado")

    # Validar productos
    for item in body.items:
        if item.productId not in products_db:
            raise HTTPException(status_code=404, detail=f"Producto {item.productId} no encontrado")

    order_id = next_id("order")
    order_date = body.orderDate or datetime.now().isoformat(timespec="seconds")
    order_number = _generate_order_number()

    new_order = {
        "id": order_id,
        "orderNumber": order_number,
        "orderDate": order_date,
        "customerId": body.customerId,
        "totalAmount": 0.0,
    }
    orders_db[order_id] = new_order

    # Crear items
    for item in body.items:
        product = products_db[item.productId]
        item_id = next_id("item")
        order_items_db[item_id] = {
            "id": item_id,
            "orderId": order_id,
            "productId": item.productId,
            "unitPrice": product["unitPrice"],
            "quantity": item.quantity,
        }

    recalculate_total(order_id)
    return _build_order(orders_db[order_id])


# ── PUT /orders/{orderId} ─────────────────────────────────────────────────────
@router.put("/orders/{orderId}", response_model=OrderOut, summary="Reemplazar completamente un pedido")
def replace_order(orderId: int, body: OrderPut):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    if body.customerId not in customers_db:
        raise HTTPException(status_code=404, detail=f"Cliente {body.customerId} no encontrado")
    for item in body.items:
        if item.productId not in products_db:
            raise HTTPException(status_code=404, detail=f"Producto {item.productId} no encontrado")

    # Eliminar items anteriores
    to_delete = [k for k, v in order_items_db.items() if v["orderId"] == orderId]
    for k in to_delete:
        del order_items_db[k]

    # Actualizar orden
    orders_db[orderId]["customerId"] = body.customerId
    orders_db[orderId]["orderDate"] = body.orderDate

    # Crear nuevos items
    for item in body.items:
        product = products_db[item.productId]
        item_id = next_id("item")
        order_items_db[item_id] = {
            "id": item_id,
            "orderId": orderId,
            "productId": item.productId,
            "unitPrice": product["unitPrice"],
            "quantity": item.quantity,
        }

    recalculate_total(orderId)
    return _build_order(orders_db[orderId])


# ── PATCH /orders/{orderId} ───────────────────────────────────────────────────
@router.patch("/orders/{orderId}", response_model=OrderOut, summary="Actualizar parcialmente un pedido")
def patch_order(orderId: int, body: OrderPatch):
    order = orders_db.get(orderId)
    if not order:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")

    if body.customerId is not None:
        if body.customerId not in customers_db:
            raise HTTPException(status_code=404, detail=f"Cliente {body.customerId} no encontrado")
        order["customerId"] = body.customerId

    if body.orderDate is not None:
        order["orderDate"] = body.orderDate

    return _build_order(order)


# ── DELETE /orders/{orderId} ──────────────────────────────────────────────────
@router.delete("/orders/{orderId}", status_code=204, summary="Eliminar un pedido")
def delete_order(orderId: int):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")

    # Eliminar items del pedido
    to_delete = [k for k, v in order_items_db.items() if v["orderId"] == orderId]
    for k in to_delete:
        del order_items_db[k]

    del orders_db[orderId]


# ── GET /orders/{orderId}/items ───────────────────────────────────────────────
@router.get("/orders/{orderId}/items", response_model=list[OrderItemOut], summary="Listar items de un pedido")
def list_order_items(orderId: int):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    items = [i for i in order_items_db.values() if i["orderId"] == orderId]
    return [_build_item(i) for i in items]


# ── POST /orders/{orderId}/items ──────────────────────────────────────────────
@router.post("/orders/{orderId}/items", response_model=OrderItemOut, status_code=201,
             summary="Agregar un item a un pedido")
def add_order_item(orderId: int, body: OrderItemCreate):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    if body.productId not in products_db:
        raise HTTPException(status_code=404, detail=f"Producto {body.productId} no encontrado")

    product = products_db[body.productId]
    item_id = next_id("item")
    new_item = {
        "id": item_id,
        "orderId": orderId,
        "productId": body.productId,
        "unitPrice": product["unitPrice"],
        "quantity": body.quantity,
    }
    order_items_db[item_id] = new_item
    recalculate_total(orderId)
    return _build_item(new_item)


# ── PATCH /orders/{orderId}/items/{itemId} ────────────────────────────────────
@router.patch("/orders/{orderId}/items/{itemId}", response_model=OrderItemOut,
              summary="Actualizar cantidad o precio de un item")
def patch_order_item(orderId: int, itemId: int, body: OrderItemPatch):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    item = order_items_db.get(itemId)
    if not item or item["orderId"] != orderId:
        raise HTTPException(status_code=404, detail=f"Item {itemId} no encontrado en pedido {orderId}")

    if body.quantity is not None:
        item["quantity"] = body.quantity
    if body.unitPrice is not None:
        item["unitPrice"] = body.unitPrice

    recalculate_total(orderId)
    return _build_item(item)


# ── DELETE /orders/{orderId}/items/{itemId} ───────────────────────────────────
@router.delete("/orders/{orderId}/items/{itemId}", status_code=204,
               summary="Eliminar un item de un pedido")
def delete_order_item(orderId: int, itemId: int):
    if orderId not in orders_db:
        raise HTTPException(status_code=404, detail=f"Pedido {orderId} no encontrado")
    item = order_items_db.get(itemId)
    if not item or item["orderId"] != orderId:
        raise HTTPException(status_code=404, detail=f"Item {itemId} no encontrado en pedido {orderId}")

    del order_items_db[itemId]
    recalculate_total(orderId)
