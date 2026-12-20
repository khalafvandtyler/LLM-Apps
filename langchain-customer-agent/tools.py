import json
from pathlib import Path
from langchain.tools import tool

DATA_DIR = Path(__file__).parent / "data"

def load_json(filename):
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)

@tool
def search_customers(search_term: str) -> str:
    """Search customers by name, email, city, or customer segment."""
    customers = load_json("customers.json")
    term = search_term.strip().lower()
    matches = [
        customer for customer in customers
        if term in customer["first_name"].lower()
        or term in customer["last_name"].lower()
        or term in customer["email"].lower()
        or term in customer["city"].lower()
        or term in customer["customer_segment"].lower()
    ]
    return json.dumps(matches, indent=2) if matches else "No matching customers found."

@tool
def get_customer_details(customer_id: int) -> str:
    """Get the profile and contact details for one customer using their customer ID."""
    customers = load_json("customers.json")
    customer = next((c for c in customers if c["customer_id"] == customer_id), None)
    return json.dumps(customer, indent=2) if customer else "Customer not found."

@tool
def get_customer_orders(customer_id: int) -> str:
    """Get all orders belonging to a customer ID, including order dates, items, totals, and statuses."""
    orders = load_json("orders.json")
    matches = [order for order in orders if order["customer_id"] == customer_id]
    return json.dumps(matches, indent=2) if matches else "No orders found for this customer."

@tool
def get_customer_payments(customer_id: int) -> str:
    """Get payment records for a customer ID, including amount, payment method, and payment status."""
    payments = load_json("payments.json")
    matches = [payment for payment in payments if payment["customer_id"] == customer_id]
    return json.dumps(matches, indent=2) if matches else "No payments found for this customer."

@tool
def summarize_customer_activity(customer_id: int) -> str:
    """Retrieve a simple summary of a customer's order count, total order value, and order statuses."""
    customers = load_json("customers.json")
    orders = load_json("orders.json")
    customer = next((c for c in customers if c["customer_id"] == customer_id), None)
    if not customer:
        return "Customer not found."
    customer_orders = [o for o in orders if o["customer_id"] == customer_id]
    total = round(sum(o["total_amount"] for o in customer_orders), 2)
    status_counts = {}
    for order in customer_orders:
        status_counts[order["status"]] = status_counts.get(order["status"], 0) + 1
    return json.dumps({
        "customer": f'{customer["first_name"]} {customer["last_name"]}',
        "customer_id": customer_id,
        "order_count": len(customer_orders),
        "total_order_value_cad": total,
        "order_status_counts": status_counts
    }, indent=2)
