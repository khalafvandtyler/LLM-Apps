from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL

_model = None


def get_model():

    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)

    return _model


def embed(text):

    return get_model().encode(
        text,
        normalize_embeddings=True
    ).tolist()


def build_customer_profile(customer, data):

    customer_id = customer["id"]

    orders = [
        o for o in data["orders"]
        if o["customer_id"] == customer_id
    ]

    order_ids = {o["id"] for o in orders}

    product_map = {
        p["id"]: p for p in data["products"]
    }

    purchased_products = []

    for item in data["order_items"]:

        if item["order_id"] in order_ids:

            product = product_map[item["product_id"]]

            purchased_products.append(
                f'{product["name"]} '
                f'({product["category"]}): '
                f'{product["description"]}'
            )

    searches = [
        s["query"]
        for s in data["searches"]
        if s["customer_id"] == customer_id
    ]

    profile = f"""
    Customer location: {customer["city"]}.

    Purchased products:
    {"; ".join(purchased_products)}.

    Search interests:
    {"; ".join(searches)}.
    """

    return profile