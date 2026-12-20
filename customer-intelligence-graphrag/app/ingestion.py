import json
from app.config import DATA_DIR

FILES = {
    "customers": "customers.json",
    "orders": "orders.json",
    "order_items": "order_items.json",
    "products": "products.json",
    "payments": "payments.json",
    "searches": "searches.json",
    "reviews": "reviews.json"
}


def load_all_data():

    data = {}

    for key, filename in FILES.items():

        with open(DATA_DIR / filename, encoding="utf-8") as file:
            data[key] = json.load(file)

    return data


def validate_references(data):

    customer_ids = {
        x["id"] for x in data["customers"]
    }

    order_ids = {
        x["id"] for x in data["orders"]
    }

    product_ids = {
        x["id"] for x in data["products"]
    }

    for order in data["orders"]:

        assert order["customer_id"] in customer_ids

    for item in data["order_items"]:

        assert item["order_id"] in order_ids
        assert item["product_id"] in product_ids

    for payment in data["payments"]:

        assert payment["order_id"] in order_ids

    for search in data["searches"]:

        assert search["customer_id"] in customer_ids

    for review in data["reviews"]:

        assert review["customer_id"] in customer_ids
        assert review["product_id"] in product_ids