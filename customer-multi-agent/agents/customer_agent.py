
import json
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "customers.json"
)


def customer_agent(state):

    print("\n[Customer Agent] Retrieving customer information...")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        customers = json.load(file)

    customer = next(
        (
            item for item in customers
            if item["customer_id"] == state["customer_id"]
        ),
        None
    )

    if customer is None:
        return {
            "customer_info": None,
            "error": f"Customer {state['customer_id']} was not found."
        }

    customer_info = f"""
Customer Profile

Customer ID: {customer['customer_id']}
Full Name: {customer['first_name']} {customer['last_name']}
Email: {customer['email']}
Location: {customer['city']}, {customer['country']}
Membership: {customer['membership']}
Registration Date: {customer['joined_date']}
"""

    return {
        "customer_info": customer_info.strip(),
        "completed_agents": (
            state.get("completed_agents", [])
            + ["customer_agent"]
        )
    }
