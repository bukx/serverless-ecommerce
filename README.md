# Serverless E-Commerce

Deployable serverless e-commerce backend with Lambda-style handlers,
local-first execution, DynamoDB persistence, and an AWS SAM deployment template.

![Architecture](./architecture.png)

## What is included

- Product catalog and checkout logic
- Lambda-style handlers for catalog, checkout, order lookup, and health
- Local in-memory repository for tests plus DynamoDB persistence in AWS
- AWS SAM template with API Gateway routes, DynamoDB, and an S3 media bucket
- Optional Stripe integration through Secrets Manager
- Unit tests using the Python standard library

## Run locally

```bash
python3 -m unittest discover -s tests -v
```

## Deploy to AWS

```bash
sam build
sam deploy --guided
```

Important parameters:

- `PaymentBackend=mock` for a no-external-dependency deployment
- `PaymentBackend=stripe` and `StripeSecretArn=...` to enable live Stripe charges

API routes after deploy:

- `GET /products`
- `POST /orders`
- `GET /orders/{order_id}`
- `GET /health`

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

The Lambda runtime uses DynamoDB automatically when `ORDERS_TABLE_NAME` is set.
Without AWS environment variables, the app falls back to the in-memory repository
so local tests still run without cloud credentials.
