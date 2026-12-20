from collections import defaultdict


def customer_metrics(data, customer_id):

    customer = next(
        (
            c for c in data["customers"]
            if c["id"] == customer_id
        ),
        None
    )

    if customer is None:
        return None

    orders = [

        o for o in data["orders"]

        if o["customer_id"] == customer_id

        and o["status"] == "COMPLETED"

    ]

    order_ids = {
        o["id"] for o in orders
    }

    payments = [

        p for p in data["payments"]

        if p["order_id"] in order_ids

    ]

    total_spend = round(
        sum(o["total"] for o in orders),
        2
    )

    return {

        "customer_id": customer_id,

        "customer_name": customer["name"],

        "city": customer["city"],

        "completed_orders": len(orders),

        "total_spend": total_spend,

        "average_order_value": (
            round(total_spend / len(orders), 2)
            if orders else 0
        ),

        "successful_payments": sum(
            p["status"] == "SUCCESS"
            for p in payments
        ),

        "failed_payments": sum(
            p["status"] == "FAILED"
            for p in payments
        )
    }


def customer_segments(data):

    segments = defaultdict(
        lambda: {
            "customers": 0,
            "orders": 0,
            "revenue": 0
        }
    )

    for customer in data["customers"]:

        metrics = customer_metrics(
            data,
            customer["id"]
        )

        if metrics["total_spend"] >= 250:

            segment = "higher_spend"

        elif metrics["completed_orders"] >= 3:

            segment = "frequent_purchaser"

        else:

            segment = "occasional_purchaser"

        segments[segment]["customers"] += 1

        segments[segment]["orders"] += (
            metrics["completed_orders"]
        )

        segments[segment]["revenue"] += (
            metrics["total_spend"]
        )

    return dict(segments)


def top_products(data, limit=10):

    product_names = {
        p["id"]: p["name"]
        for p in data["products"]
    }

    completed_orders = {
        o["id"]
        for o in data["orders"]
        if o["status"] == "COMPLETED"
    }

    units = defaultdict(int)

    for item in data["order_items"]:

        if item["order_id"] in completed_orders:

            units[item["product_id"]] += (
                item["quantity"]
            )

    return [

        {
            "product": product_names[product_id],
            "units_sold": quantity
        }

        for product_id, quantity in sorted(
            units.items(),
            key=lambda x: x[1],
            reverse=True
        )[:limit]

    ]