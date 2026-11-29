import os
import time

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError

TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "ActivityualInsights")
ENDPOINT_URL = os.getenv("DYNAMODB_ENDPOINT_URL") or None
REGION = os.getenv("AWS_REGION", "ap-south-1")


def create_table() -> None:
    client = boto3.client("dynamodb", endpoint_url=ENDPOINT_URL, region_name=REGION)
    for attempt in range(30):
        try:
            existing = client.list_tables()["TableNames"]
            if TABLE_NAME not in existing:
                client.create_table(
                    TableName=TABLE_NAME,
                    KeySchema=[
                        {"AttributeName": "PK", "KeyType": "HASH"},
                        {"AttributeName": "SK", "KeyType": "RANGE"},
                    ],
                    AttributeDefinitions=[
                        {"AttributeName": "PK", "AttributeType": "S"},
                        {"AttributeName": "SK", "AttributeType": "S"},
                    ],
                    BillingMode="PAY_PER_REQUEST",
                )
                client.get_waiter("table_exists").wait(TableName=TABLE_NAME)
            print(f"DynamoDB table ready: {TABLE_NAME}")
            return
        except (EndpointConnectionError, ClientError):
            if attempt == 29:
                raise
            time.sleep(1)


if __name__ == "__main__":
    create_table()
