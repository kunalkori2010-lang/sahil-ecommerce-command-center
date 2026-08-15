from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.services.analytics import calculate_order_profit


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# CREATE ORDER
@router.post(
    "/",
    response_model=schemas.OrderResponse
)
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(get_db)
):

    customer = db.query(
        models.Customer
    ).filter(
        models.Customer.id == order.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    product = db.query(
        models.Product
    ).filter(
        models.Product.id == order.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing_order = db.query(
        models.Order
    ).filter(
        models.Order.order_number == order.order_number
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=400,
            detail="Order number already exists"
        )

    new_order = models.Order(
        order_number=order.order_number,
        customer_id=order.customer_id,
        product_id=order.product_id,
        quantity=order.quantity,
        selling_price=order.selling_price,
        shipping_cost=order.shipping_cost,
        rto_cost=order.rto_cost,
        other_cost=order.other_cost,
        status=order.status.upper()
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    # Save initial lifecycle event
    event = models.OrderEvent(
        order_id=new_order.id,
        status=new_order.status,
        reason="Order created"
    )

    db.add(event)
    db.commit()

    return new_order


# GET ALL ORDERS
@router.get("/")
def get_orders(
    db: Session = Depends(get_db)
):

    orders = db.query(
        models.Order
    ).all()

    result = []

    for order in orders:

        product = db.query(
            models.Product
        ).filter(
            models.Product.id == order.product_id
        ).first()

        customer = db.query(
            models.Customer
        ).filter(
            models.Customer.id == order.customer_id
        ).first()

        profit = calculate_order_profit(
            order,
            product.cost_price
        )

        result.append({
            "id": order.id,

            "order_number": order.order_number,

            "customer": customer.name,

            "product": product.name,

            "quantity": order.quantity,

            "selling_price": float(order.selling_price),

            "status": order.status,

            "profit_loss": round(
                profit,
                2
            )
        })

    return result


# GET ONE ORDER
@router.get("/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):

    order = db.query(
        models.Order
    ).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    product = order.product
    customer = order.customer

    profit = calculate_order_profit(
        order,
        product.cost_price
    )

    return {
        "id": order.id,
        "order_number": order.order_number,

        "customer": customer.name,
        "product": product.name,

        "quantity": order.quantity,

        "selling_price": float(
            order.selling_price
        ),

        "shipping_cost": float(
            order.shipping_cost or 0
        ),

        "rto_cost": float(
            order.rto_cost or 0
        ),

        "other_cost": float(
            order.other_cost or 0
        ),

        "status": order.status,

        "profit_loss": round(
            profit,
            2
        )
    }


# UPDATE ORDER
@router.put("/{order_id}")
def update_order(
    order_id: int,
    updated_order: schemas.OrderUpdate,
    db: Session = Depends(get_db)
):

    order = db.query(
        models.Order
    ).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    update_data = updated_order.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(
            order,
            key,
            value
        )

    db.commit()
    db.refresh(order)

    return {
        "message": "Order updated successfully",
        "order_id": order.id
    }


# UPDATE ORDER STATUS
@router.put("/{order_id}/status")
def update_order_status(
    order_id: int,
    data: schemas.OrderStatusUpdate,
    db: Session = Depends(get_db)
):

    allowed_statuses = [
        "ORDERED",
        "PICKED_UP",
        "SHIPPED",
        "DELIVERED",
        "CANCELLED",
        "RETURNED",
        "RTO"
    ]

    new_status = data.status.upper()

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    order = db.query(
        models.Order
    ).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    order.status = new_status

    event = models.OrderEvent(
        order_id=order.id,
        status=new_status,
        reason=data.reason
    )

    db.add(event)
    db.commit()
    db.refresh(order)

    return {
        "message": "Order status updated",
        "order_id": order.id,
        "new_status": order.status
    }


# ORDER HISTORY
@router.get("/{order_id}/history")
def order_history(
    order_id: int,
    db: Session = Depends(get_db)
):

    order = db.query(
        models.Order
    ).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    events = db.query(
        models.OrderEvent
    ).filter(
        models.OrderEvent.order_id == order_id
    ).order_by(
        models.OrderEvent.event_time
    ).all()

    return events


# DELETE ORDER
@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
):

    order = db.query(
        models.Order
    ).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    db.delete(order)
    db.commit()

    return {
        "message": "Order deleted successfully"
    }