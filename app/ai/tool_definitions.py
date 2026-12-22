tools = [
    {
        "name": "get_product_stock",
        "description": (
            "Consult the inventory quantity and price of a product "
            "using its SKU. Use this when the user asks about "
            "product availability or stock."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "sku": {
                    "type": "string",
                    "description": "The product SKU."
                }
            },
            "required": ["sku"],
            "additionalProperties": False
        },
    },
    {
        "name": "get_customer_orders",
        "description": (
            "Retrieve recent orders belonging to a customer. "
            "Use this when the user asks about customer orders."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "The customer ID."
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of orders to return."
                }
            },
            "required": ["customer_id", "limit"],
            "additionalProperties": False
        },
    }
]

search_documents = {
    "name": "search_documents",
    "description": (
        "Search the company's documents, such as policies, deadlines and "
        "procedures. Returns the closest passages, which may be unrelated."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "question": {
                "type": "string",
                "description": "A complete question, understandable without the conversation."
            }
        },
        "required": ["question"],
        "additionalProperties": False
    },
}


def tools_for(prompt_version: str) -> list[dict]:
    """Offer document search only with the instructions that teach how to cite."""
    return [*tools, search_documents] if prompt_version == "v3" else tools
