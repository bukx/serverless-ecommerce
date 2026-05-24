# Serverless E-commerce Platform — Architecture

> Serverless e-commerce learning project on AWS Lambda, API Gateway, and DynamoDB, designed to scale to high transaction volumes.
> Repo: [github.com/bukx/serverless-ecommerce](https://github.com/bukx/serverless-ecommerce)

![Architecture](./architecture.png)

## Mermaid view

```mermaid
flowchart LR
    U(["🛍️ Shoppers"])

    subgraph Edge["Media + Static Delivery"]
        CF["CloudFront<br/>low-latency cache"]
        S3I["S3<br/>product images"]
        CF -- origin --> S3I
    end

    subgraph API["API Layer"]
        GW["API Gateway<br/>REST"]
    end

    subgraph Compute["Compute — Lambda"]
        FCAT["Catalog"]
        FCART["Cart"]
        FCHK["Checkout / Payments"]
        FORD["Orders"]
    end

    subgraph Pay["Secure Payments"]
        KMS["AWS KMS<br/>encrypt secrets"]
        STR["Stripe API"]
    end

    DDB[("DynamoDB<br/>high-volume tables")]

    subgraph CICD["CI/CD — Infra as Code"]
        GH["GitHub Actions<br/>lint · test · deploy"]
        SAM["AWS SAM /<br/>CloudFormation"]
    end

    U --> CF
    U -- API calls --> GW
    GW --> FCAT & FCART & FCHK & FORD
    FCAT --> DDB
    FCART --> DDB
    FORD --> DDB
    FCHK --> DDB
    FCHK -- decrypt key --> KMS
    FCHK -- charge --> STR
    GH -. deploy .-> SAM
    SAM -. provisions .-> GW
```

## Components & data flow

| Layer | Service | Responsibility |
|-------|---------|----------------|
| Edge / media | **CloudFront + S3** | Serve product images with low-latency edge caching; S3 is the origin. |
| API | **API Gateway (REST)** | Single HTTPS entry point; routes to per-domain Lambdas. |
| Compute | **Lambda** | Stateless functions for catalog, cart, checkout/payments, orders — scale horizontally with traffic. |
| Data | **DynamoDB** | On-demand NoSQL tables sized for high transaction volume. |
| Payments | **KMS + Stripe** | KMS decrypts the Stripe secret at runtime; checkout Lambda charges via the Stripe API. |
| Delivery | **GitHub Actions + SAM/CloudFormation** | On push to `main`: lint → test → deploy IaC stack. |

## Design notes
- **Scale to high volume:** Lambda concurrency + DynamoDB on-demand capacity remove fixed server limits.
- **Secrets never in code:** Stripe key stays encrypted; only KMS-authorized Lambdas can decrypt.
- **Reproducible infra:** the entire stack (API GW, Lambdas, tables, CloudFront) is described in SAM templates.

## Render the PNG
```bash
python architecture.py   # requires: pip install diagrams  +  graphviz binary
```
