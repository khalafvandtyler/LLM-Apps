
import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Initialize MCP server
mcp = FastMCP("Customer Search Server")

# Load customer database
DATA_FILE = Path(__file__).parent / "customers.json"


def load_customers():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("customers", [])


@mcp.tool()
def search_customer(client_number: str) -> dict:
    """
    Search for a customer using their exact client number.

    Args:
        client_number: Customer client number, e.g. C10001.

    Returns:
        Matching customer information or an error.
    """

    if not client_number or not client_number.strip():
        return {
            "success": False,
            "message": "Client number is required."
        }

    customers = load_customers()

    normalized_number = client_number.strip().upper()

    for customer in customers:
        if customer["client_number"].upper() == normalized_number:
            return {
                "success": True,
                "customer": customer
            }

    return {
        "success": False,
        "message": f"No customer found for {normalized_number}"
    }


@mcp.tool()
def list_customers() -> dict:
    """
    Return all customer client numbers and company names.
    Does not return sensitive customer account details.
    """

    customers = load_customers()

    results = [
        {
            "client_number": c["client_number"],
            "company_name": c["company_name"]
        }
        for c in customers
    ]

    return {
        "success": True,
        "total": len(results),
        "customers": results
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
