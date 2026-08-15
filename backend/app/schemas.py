from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


# --------------------
# CUSTOMER
# --------------------

class CustomerCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None


class CustomerResponse(CustomerCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --------------------
# PRODUCT
# --------------------

class ProductCreate(BaseModel):
    name: str
    sku: Optional[str] = None
    cost_price: Decimal
    selling_price: Decimal


class ProductResponse(ProductCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --------------------
# ORDER
# --------------------

class OrderCreate(BaseModel):
    order_number: str

    customer_id: int
    product_id: int

    quantity: int = 1

    selling_price: Decimal

    shipping_cost: Decimal = 0
    rto_cost: Decimal = 0
    other_cost: Decimal = 0

    status: str = "ORDERED"


class OrderUpdate(BaseModel):
    customer_id: Optional[int] = None
    product_id: Optional[int] = None
    quantity: Optional[int] = None

    selling_price: Optional[Decimal] = None

    shipping_cost: Optional[Decimal] = None
    rto_cost: Optional[Decimal] = None
    other_cost: Optional[Decimal] = None


class OrderStatusUpdate(BaseModel):
    status: str
    reason: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    order_number: str

    customer_id: int
    product_id: int

    quantity: int

    selling_price: Decimal
    shipping_cost: Decimal
    rto_cost: Decimal
    other_cost: Decimal

    status: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --------------------
# ORDER EVENT
# --------------------

class OrderEventResponse(BaseModel):
    id: int
    order_id: int
    status: str
    reason: Optional[str]
    event_time: datetime

    model_config = ConfigDict(from_attributes=True)