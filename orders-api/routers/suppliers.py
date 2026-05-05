from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import math

from database import suppliers_db, products_db, next_id
from schemas import SupplierOut, SupplierCreate, SupplierPatch, PaginatedSuppliers, ProductOut

router = APIRouter(tags=["Suppliers"])


def _build_product_no_supplier(p: dict) -> ProductOut:
    return ProductOut(**p)


@router.get("/suppliers", response_model=PaginatedSuppliers, summary="Listar proveedores")
def list_suppliers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    country: Optional[str] = None,
    search: Optional[str] = None,
):
    suppliers = list(suppliers_db.values())

    if country:
        suppliers = [s for s in suppliers if s["country"].lower() == country.lower()]
    if search:
        suppliers = [s for s in suppliers if search.lower() in s["companyName"].lower()]

    total = len(suppliers)
    total_pages = math.ceil(total / limit) if total else 1
    start = (page - 1) * limit
    paginated = suppliers[start:start + limit]

    return PaginatedSuppliers(
        data=[SupplierOut(**s) for s in paginated],
        page=page, limit=limit, total=total, totalPages=total_pages
    )


@router.get("/suppliers/{supplierId}", response_model=SupplierOut, summary="Consultar proveedor")
def get_supplier(supplierId: int):
    s = suppliers_db.get(supplierId)
    if not s:
        raise HTTPException(status_code=404, detail=f"Proveedor {supplierId} no encontrado")
    return SupplierOut(**s)


@router.get("/suppliers/{supplierId}/products", response_model=list[ProductOut],
            summary="Listar productos de un proveedor")
def get_supplier_products(supplierId: int):
    if supplierId not in suppliers_db:
        raise HTTPException(status_code=404, detail=f"Proveedor {supplierId} no encontrado")
    return [_build_product_no_supplier(p) for p in products_db.values() if p["supplierId"] == supplierId]


@router.post("/suppliers", response_model=SupplierOut, status_code=201, summary="Crear proveedor")
def create_supplier(body: SupplierCreate):
    sid = next_id("supplier")
    new_supplier = {"id": sid, **body.model_dump()}
    suppliers_db[sid] = new_supplier
    return SupplierOut(**new_supplier)


@router.patch("/suppliers/{supplierId}", response_model=SupplierOut, summary="Actualizar parcialmente proveedor")
def patch_supplier(supplierId: int, body: SupplierPatch):
    s = suppliers_db.get(supplierId)
    if not s:
        raise HTTPException(status_code=404, detail=f"Proveedor {supplierId} no encontrado")
    for field, value in body.model_dump(exclude_unset=True).items():
        s[field] = value
    return SupplierOut(**s)
