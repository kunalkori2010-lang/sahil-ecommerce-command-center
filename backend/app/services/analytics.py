def calculate_delivered_profit(
    selling_price,
    product_cost,
    shipping_cost,
    other_cost
):
    return (
        float(selling_price)
        - float(product_cost)
        - float(shipping_cost)
        - float(other_cost)
    )


def calculate_order_profit(order, product_cost):

    selling_price = float(order.selling_price)
    shipping_cost = float(order.shipping_cost or 0)
    rto_cost = float(order.rto_cost or 0)
    other_cost = float(order.other_cost or 0)
    product_cost = float(product_cost)

    status = order.status.upper()

    # Successful sale
    if status == "DELIVERED":
        return (
            selling_price
            - product_cost
            - shipping_cost
            - other_cost
        )

    # Product returned to seller.
    # Hackathon assumption:
    # product remains reusable,
    # so product cost is not treated as permanently lost.
    if status == "RTO":
        return -(
            shipping_cost
            + rto_cost
            + other_cost
        )

    if status == "RETURNED":
        return -(
            shipping_cost
            + rto_cost
            + other_cost
        )

    if status == "CANCELLED":
        return -other_cost

    # Order still active
    return 0


def calculate_rate(count, total):

    if total == 0:
        return 0

    return round(
        (count / total) * 100,
        2
    )