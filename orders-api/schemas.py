from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ── Supplier ──────────────────────────────────────────────────────────────────
class SupplierOut(BaseModel):
    id: int
    companyName: str
    contactName: str
    contactTitle: str
    city: str
    country: str
    phone: str
    fax: Optional[str] = None


class SupplierCreate(BaseModel):
    companyName: str
    contactName: str
    contactTitle: str
    city: str
    country: str
    phone: str
    fax: Optional[str] = None


class SupplierPatch(BaseModel):
    companyName: Optional[str] = None
    contactName: Optional[str] = None
    contactTitle: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    phone: Optional[str] = None
    fax: Optional[str] = None


# ── Product ───────────────────────────────────────────────────────────────────
class ProductOut(BaseModel):
    id: int
    productName: str
    supplierId: int
    unitPrice: float
    package: str
    isDiscontinued: bool
    supplier: Optional[SupplierOut] = None


class ProductCreate(BaseModel):
    productName: str
    supplierId: int
    unitPrice: float = Field(gt=0)
    package: str
    isDiscontinued: bool = False


class ProductPatch(BaseModel):
    productName: Optional[str] = None
    supplierId: Optional[int] = None
    unitPrice: Optional[float] = Field(default=None, gt=0)
    package: Optional[str] = None
    isDiscontinued: Optional[bool] = None


# ── Customer ──────────────────────────────────────────────────────────────────
class CustomerOut(BaseModel):
    id: int
    firstName: str
    lastName: str
    city: str
    country: str
    phone: str


class CustomerCreate(BaseModel):
    firstName: str
    lastName: str
    city: str
    country: str
    phone: str


class CustomerPatch(BaseModel):
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    phone: Optional[str] = None


# ── OrderItem ─────────────────────────────────────────────────────────────────
class OrderItemOut(BaseModel):
    id: int
    orderId: int
    productId: int
    unitPrice: float
    quantity: int
    product: Optional[ProductOut] = None


class OrderItemCreate(BaseModel):
    productId: int
    quantity: int = Field(gt=0)


class OrderItemPatch(BaseModel):
    quantity: Optional[int] = Field(default=None, gt=0)
    unitPrice: Optional[float] = Field(default=None, gt=0)


# ── Order ─────────────────────────────────────────────────────────────────────
class OrderOut(BaseModel):
    id: int
    orderNumber: str
    orderDate: str
    totalAmount: float
    customerId: int
    customer: Optional[CustomerOut] = None
    items: Optional[List[OrderItemOut]] = None


class OrderCreate(BaseModel):
    customerId: int
    items: List[OrderItemCreate] = Field(min_length=1)
    orderDate: Optional[str] = None


class OrderPut(BaseModel):
    customerId: int
    orderDate: str
    items: List[OrderItemCreate] = Field(min_length=1)


class OrderPatch(BaseModel):
    customerId: Optional[int] = None
    orderDate: Optional[str] = None
    status: Optional[str] = None


# ── Pagination ────────────────────────────────────────────────────────────────
class PaginatedOrders(BaseModel):
    data: List[OrderOut]
    page: int
    limit: int
    total: int
    totalPages: int


class PaginatedProducts(BaseModel):
    data: List[ProductOut]
    page: int
    limit: int
    total: int
    totalPages: int


class PaginatedCustomers(BaseModel):
    data: List[CustomerOut]
    page: int
    limit: int
    total: int
    totalPages: int


class PaginatedSuppliers(BaseModel):
    data: List[SupplierOut]
    page: int
    limit: int
    total: int
    totalPages: int


# ── Error ─────────────────────────────────────────────────────────────────────
class ErrorResponse(BaseModel):
    error: str
    message: str
    statusCode: int
