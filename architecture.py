"""Serverless E-commerce Platform — architecture diagram.
Run: python architecture.py  (outputs architecture.png)
"""
from diagrams import Diagram, Cluster, Edge
from diagrams.aws.network import CloudFront, APIGateway
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Dynamodb
from diagrams.aws.storage import S3
from diagrams.aws.security import KMS
from diagrams.aws.management import Cloudformation
from diagrams.onprem.client import Users
from diagrams.onprem.vcs import Github
from diagrams.saas.payment import Stripe

graph_attr = {"fontsize": "18", "bgcolor": "white", "pad": "0.6", "splines": "spline"}

with Diagram(
    "Serverless E-commerce Platform",
    filename="architecture",
    show=False,
    direction="LR",
    graph_attr=graph_attr,
):
    users = Users("Shoppers")

    with Cluster("Static + Media Delivery"):
        cdn = CloudFront("CloudFront\n(low-latency cache)")
        media = S3("S3\nproduct images")
        cdn >> Edge(label="origin") >> media

    with Cluster("API Layer"):
        api = APIGateway("API Gateway\nREST")

    with Cluster("Compute — Lambda"):
        fn_catalog = Lambda("Catalog")
        fn_cart = Lambda("Cart")
        fn_checkout = Lambda("Checkout /\nPayments")
        fn_orders = Lambda("Orders")

    with Cluster("Data"):
        ddb = Dynamodb("DynamoDB\nhigh-volume tables")

    with Cluster("Secure Payments"):
        kms = KMS("KMS\nencrypt secrets")
        stripe = Stripe("Stripe API")

    with Cluster("CI/CD — Infra as Code"):
        gh = Github("GitHub Actions\nlint / test / deploy")
        sam = Cloudformation("AWS SAM /\nCloudFormation")

    # request paths
    users >> Edge(color="darkgreen") >> cdn
    users >> Edge(color="darkgreen", label="API calls") >> api
    api >> [fn_catalog, fn_cart, fn_checkout, fn_orders]
    [fn_catalog, fn_cart, fn_orders] >> Edge(color="navy") >> ddb
    fn_checkout >> Edge(color="navy") >> ddb
    fn_checkout >> Edge(color="firebrick", label="decrypt key") >> kms
    fn_checkout >> Edge(color="firebrick", label="charge") >> stripe

    # deploy path
    gh >> Edge(style="dashed", label="deploy") >> sam
    sam >> Edge(style="dashed") >> api
