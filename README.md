# Serverless E-Commerce

Buildable MVP for a serverless e-commerce backend with Lambda-style handlers,
local-first execution, and an AWS SAM template stub for deployment wiring.

![Architecture](./architecture.png)

## What is included

- Product catalog and checkout logic
- Lambda-style handlers for catalog, order creation, and order lookup
- In-memory repository for local runs and tests
- AWS SAM template stub showing how to wire the handlers
- Unit tests using the Python standard library

## Run locally

```bash
python3 -m unittest discover -s tests -v
```

## Example events

```python
from serverless_ecommerce.handlers import list_products_handler, create_order_handler

catalog = list_products_handler({}, None)
order = create_order_handler(
    {
        "body": {
            "customer_email": "buyer@example.com",
            "items": [
                {"product_id": "sku-hoodie", "quantity": 2},
                {"product_id": "sku-mug", "quantity": 1},
            ],
        }
    },
    None,
)
```

## Deployment notes

The `template.yaml` file is intentionally small. It gives the repo a clean path
to SAM deployment later without requiring AWS credentials to run the project now.
