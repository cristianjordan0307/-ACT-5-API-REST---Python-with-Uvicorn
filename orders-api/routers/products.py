from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import math

from database import products_db, suppliers_db, order_items_db, next_id
from schemas import ProductOut, ProductCreate, ProductPatch, PaginatedProducts, SupplierOut

router = APIRouter(tags=["Products"])


def _build_product(p: dict) -> ProductOut:
    supplier = suppliers_db.get(p["supplierId"])
    return ProductOut(**p, supplier=SupplierOut(**supplier) if supplier else None)


@router.get("/products", response_model=PaginatedProducts, summary="Listar productos")
def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    supplierId: Optional[int] = None,
    search: Optional[str] = None,
    discontinued: Optional[bool] = None,
):
    products = list(products_db.values())

    if supplierId:
        products = [p for p in products if p["supplierId"] == supplierId]
    if search:
        products = [p for p in products if search.lower() in p["productName"].lower()]
    if discontinued is not None:
        products = [p for p in products if p["isDiscontinued"] == discontinued]

    total = len(products)
    total_pages = math.ceil(total / limit) if total else 1
    start = (page - 1) * limit
    paginated = products[start:start + limit]

    return PaginatedProducts(
        data=[_build_product(p) for p in paginated],
        page=page, limit=limit, total=total, totalPages=total_pages
    )


@router.get("/products/{productId}", response_model=ProductOut, summary="Consultar detalle de producto")
def get_product(productId: int):
    p = products_db.get(productId)
    if not p:
        raise HTTPException(status_code=404, detail=f"Producto {productId} no encontrado")
    return _build_product(p)


@router.post("/products", response_model=ProductOut, status_code=201, summary="Crear producto")
def create_product(body: ProductCreate):
    if body.supplierId not in suppliers_db:
        raise HTTPException(status_code=404, detail=f"Proveedor {body.supplierId} no encontrado")
    pid = next_id("product")
    new_product = {"id": pid, **body.model_dump()}
    products_db[pid] = new_product
    return _build_product(new_product)


@router.put("/products/{productId}", response_model=ProductOut, summary="Reemplazar producto")
def replace_product(productId: int, body: ProductCreate):
    if productId not in products_db:
        raise HTTPException(status_code=404, detail=f"Producto {productId} no encontrado")
    if body.supplierId not in suppliers_db:
        raise HTTPException(status_code=404, detail=f"Proveedor {body.supplierId} no encontrado")
    products_db[productId] = {"id": productId, **body.model_dump()}
    return _build_product(products_db[productId])


@router.patch("/products/{productId}", response_model=ProductOut, summary="Actualizar parcialmente producto")
def patch_product(productId: int, body: ProductPatch):
    p = products_db.get(productId)
    if not p:
        raise HTTPException(status_code=404, detail=f"Producto {productId} no encontrado")
    for field, value in body.model_dump(exclude_unset=True).items():
        p[field] = value
    return _build_product(p)


@router.delete("/products/{productId}", status_code=204, summary="Eliminar producto")
def delete_product(productId: int):
    if productId not in products_db:
        raise HTTPException(status_code=404, detail=f"Producto {productId} no encontrado")
    # Verificar dependencias en items de pedidos activos
    in_use = any(i["productId"] == productId for i in order_items_db.values())
    if in_use:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar el producto porque está en uno o más pedidos activos. Considere marcarlo como discontinuado."
        )
    del products_db[productId]
