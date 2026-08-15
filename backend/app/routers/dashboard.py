from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app import models
from backend.app.services.analytics import (
    calculate_order_profit,
    calculate_rate
)


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/")
def dashboard(
    db: Session = Depends(get_db)
):

    orders = db.query(
        models.Order
    ).all()

    total_orders = len(orders)

    delivered = 0
    cancelled = 0
    returned = 0
    rto = 0

    total_revenue = 0
    net_profit = 0

    for order in orders:

        status = order.status.upper()

        if status == "DELIVERED":
            delivered += 1

            total_revenue += float(
                order.selling_price
            )

        elif status == "CANCELLED":
            cancelled += 1

        elif status == "RETURNED":
            returned += 1

        elif status == "RTO":
            rto += 1

        product = db.query(
            models.Product
        ).filter(
            models.Product.id == order.product_id
        ).first()

        if product:
            profit = calculate_order_profit(
                order,
                product.cost_price
            )

            net_profit += profit

    rto_rate = calculate_rate(
        rto,
        total_orders
    )

    return_rate = calculate_rate(
        returned,
        total_orders
    )

    cancellation_rate = calculate_rate(
        cancelled,
        total_orders
    )

    return {

        "total_orders": total_orders,

        "delivered": delivered,

        "cancelled": cancelled,

        "returned": returned,

        "rto": rto,

        "total_revenue": round(
            total_revenue,
            2
        ),

        "net_profit": round(
            net_profit,
            2
        ),

        "rto_rate": rto_rate,

        "return_rate": return_rate,

        "cancellation_rate": cancellation_rate
    }