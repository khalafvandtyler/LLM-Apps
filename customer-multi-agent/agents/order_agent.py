import json

from pathlib import Path
from langchain_core.messages import HumanMessage

from llm import llm


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "orders.json"
)


def order_agent(state):

    print("\n[Order Agent] Retrieving order history...")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        orders = json.load(file)

    customer_orders = [
        order for order in orders
        if order["customer_id"] == state["customer_id"]
    ]

    if not customer_orders:

        return {
            "order_info": "No orders found for this customer.",
            "completed_agents": (
                state.get("completed_agents", [])
                + ["order_agent"]
            )
        }

    total_spending = sum(
        order["amount"] for order in customer_orders
    )

    delivered_orders = sum(
        1 for order in customer_orders
        if order["status"] == "Delivered"
    )

    processing_orders = sum(
        1 for order in customer_orders
        if order["status"] == "Processing"
    )

    statistics = {
        "total_orders": len(customer_orders),
        "total_spending_cad": total_spending,
        "delivered_orders": delivered_orders,
        "processing_orders": processing_orders,
        "orders": customer_orders
    }

    prompt = f"""
You are an order management specialist.

Analyze this order information:

{json.dumps(statistics, indent=2)}

Provide:

1. Number of orders
2. Products purchased
3. Total spending in CAD
4. Delivered orders
5. Processing orders
6. Purchasing patterns

Use the supplied calculated statistics.
Do not invent information.
"""

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    return {
        "order_info": response.content,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["order_agent"]
        )
    }