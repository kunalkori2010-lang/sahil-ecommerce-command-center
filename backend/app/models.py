from unittest.mock import Base

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    Text
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)
    email = Column(String(150))
    phone = Column(String(20))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    orders = relationship(
        "Order",
        back_populates="customer"
    )


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    sku = Column(
        String(50),
        unique=True,
        nullable=True
    )

    cost_price = Column(
        Numeric(10, 2),
        nullable=False
    )

    selling_price = Column(
        Numeric(10, 2),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    orders = relationship(
        "Order",
        back_populates="product"
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    quantity = Column(
        Integer,
        default=1
    )

    selling_price = Column(
        Numeric(10, 2),
        nullable=False
    )

    shipping_cost = Column(
        Numeric(10, 2),
        default=0
    )

    rto_cost = Column(
        Numeric(10, 2),
        default=0
    )

    other_cost = Column(
        Numeric(10, 2),
        default=0
    )

    status = Column(
        String(30),
        default="ORDERED"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    customer = relationship(
        "Customer",
        back_populates="orders"
    )

    product = relationship(
        "Product",
        back_populates="orders"
    )

    events = relationship(
        "OrderEvent",
        back_populates="order",
        cascade="all, delete-orphan"
    )


class OrderEvent(Base):
    __tablename__ = "order_events"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False
    )

    reason = Column(Text)

    event_time = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    order = relationship(
        "Order",
        back_populates="events"
    )