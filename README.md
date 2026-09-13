# Serverless E-Commerce Backend

Deployable e-commerce backend built with Lambda-style Python handlers, DynamoDB persistence, API Gateway routes, and AWS SAM. The repo is structured so the same application logic can run locally with an in-memory repository or in AWS with managed services.

![Architecture](./architecture.png)

## Why this repo matters

This project is a clean example of how to design a small commerce service as a serverless application instead of a long-running monolith. It keeps the business logic testable locally while still mapping cleanly to AWS primitives.

## What is included

- catalog, order creation, order lookup, and health endpoints
- Lambda-style handlers under `src/`
- local test path with in-memory persistence
- AWS SAM deployment template for API Gateway, DynamoDB, and S3
- optional Stripe-backed payment flow via Secrets Manager integration

## API surface

After deployment, the stack exposes:
- `GET /products`
- `POST /orders`
- `GET /orders/{order_id}`
- `GET /health`

## Run locally

```bash
python3 -m unittest discover -s tests -v
```

For an API-like local loop, `sam local start-api` will exercise the same handlers defined in `template.yaml`.

## Deploy to AWS

```bash
sam build
sam deploy --guided
```

Important parameters:
- `PaymentBackend=mock` for a no-external-dependency deployment
- `PaymentBackend=stripe` and `StripeSecretArn=...` for live Stripe charges

## Example usage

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

## Deployment behavior

When `ORDERS_TABLE_NAME` is set, the runtime uses DynamoDB persistence. Without AWS environment variables, the application falls back to the in-memory repository so local development and tests work without cloud credentials.

The checkout flow persists a `pending_payment` order before charging and updates it to `paid`, `payment_processing`, or `payment_failed` so failed downstream payments do not silently erase checkout attempts.

## Repository layout

```text
.
|-- src/                # application logic and Lambda-style handlers
|-- tests/              # unit tests
|-- template.yaml       # AWS SAM stack
|-- architecture.py     # diagram source
`-- architecture.png    # rendered architecture diagram
```

## What this demonstrates

- serverless API design for a commerce workflow
- separation between business logic and infrastructure adapters
- local-first testing for cloud-native applications
- straightforward AWS deployment with SAM
