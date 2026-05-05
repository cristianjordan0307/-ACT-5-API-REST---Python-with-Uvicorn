from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import math

from database import customers_db, orders_db, next_id
from schemas import CustomerOut, CustomerCreate, CustomerPatch, PaginatedCustomers

router = APIRouter(tags=["Customers"])


@router.get("/customers", response_model=PaginatedCustomers, summary="Listar clientes")
def list_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    country: Optional[str] = None,
    city: Optional[str] = None,
    search: Optional[str] = None,
):
    customers = list(customers_db.values())

    if country:
        customers = [c for c in customers if c["country"].lower() == country.lower()]
    if city:
        customers = [c for c in customers if c["city"].lower() == city.lower()]
    if search:
        customers = [
            c for c in customers
            if search.lower() in c["firstName"].lower() or search.lower() in c["lastName"].lower()
        ]

    total = len(customers)
    total_pages = math.ceil(total / limit) if total else 1
    start = (page - 1) * limit
    paginated = customers[start:start + limit]

    return PaginatedCustomers(
        data=[CustomerOut(**c) for c in paginated],
        page=page, limit=limit, total=total, totalPages=total_pages
    )


@router.get("/customers/{customerId}", response_model=CustomerOut, summary="Consultar detalle de cliente")
def get_customer(customerId: int):
    c = customers_db.get(customerId)
    if not c:
        raise HTTPException(status_code=404, detail=f"Cliente {customerId} no encontrado")
    return CustomerOut(**c)


@router.get("/customers/{customerId}/orders", summary="Listar pedidos de un cliente")
def get_customer_orders(customerId: int):
    if customerId not in customers_db:
        raise HTTPException(status_code=404, detail=f"Cliente {customerId} no encontrado")
    return [o for o in orders_db.values() if o["customerId"] == customerId]


@router.post("/customers", response_model=CustomerOut, status_code=201, summary="Crear cliente")
def create_customer(body: CustomerCreate):
    cid = next_id("customer")
    new_customer = {"id": cid, **body.model_dump()}
    customers_db[cid] = new_customer
    return CustomerOut(**new_customer)


@router.patch("/customers/{customerId}", response_model=CustomerOut, summary="Actualizar parcialmente cliente")
def patch_customer(customerId: int, body: CustomerPatch):
    c = customers_db.get(customerId)
    if not c:
        raise HTTPException(status_code=404, detail=f"Cliente {customerId} no encontrado")
    for field, value in body.model_dump(exclude_unset=True).items():
        c[field] = value
    return CustomerOut(**c)
