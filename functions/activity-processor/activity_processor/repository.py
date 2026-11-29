import os
from decimal import Decimal
from typing import Any

import boto3
from boto3.dynamodb.conditions import Key


def _decimal_safe(value: Any) -> Any:
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {key: _decimal_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_decimal_safe(item) for item in value]
    return value


class DynamoInsightRepository:
    def __init__(
        self,
        *,
        table_name: str | None = None,
        endpoint_url: str | None = None,
        region_name: str | None = None,
    ) -> None:
        table_name = table_name or os.getenv("DYNAMODB_TABLE_NAME", "ActivityualInsights")
        endpoint_url = (
            endpoint_url if endpoint_url is not None else os.getenv("DYNAMODB_ENDPOINT_URL")
        )
        region_name = region_name or os.getenv("AWS_REGION", "ap-south-1")
        resource = boto3.resource(
            "dynamodb",
            endpoint_url=endpoint_url or None,
            region_name=region_name,
        )
        self.table = resource.Table(table_name)

    @staticmethod
    def keys(user_id: str, activity_id: str) -> dict[str, str]:
        return {"PK": f"USER#{user_id}", "SK": f"ACTIVITY#{activity_id}"}

    def get_insight(self, user_id: str, activity_id: str) -> dict[str, Any] | None:
        response = self.table.get_item(Key=self.keys(user_id, activity_id))
        return response.get("Item")

    def put_insight(self, insight: dict[str, Any]) -> None:
        item = {
            **self.keys(insight["userId"], insight["activityId"]),
            **insight,
        }
        self.table.put_item(Item=_decimal_safe(item))

    def delete_insight(self, user_id: str, activity_id: str) -> None:
        self.table.delete_item(Key=self.keys(user_id, activity_id))

    def list_user_insights(self, user_id: str) -> list[dict[str, Any]]:
        response = self.table.query(KeyConditionExpression=Key("PK").eq(f"USER#{user_id}"))
        return response.get("Items", [])

    def find_recommendation(
        self, user_id: str, recommendation_id: str
    ) -> tuple[dict[str, Any], dict[str, Any]] | None:
        for insight in self.list_user_insights(user_id):
            for recommendation in insight.get("recommendations", []):
                if recommendation.get("id") == recommendation_id:
                    return insight, recommendation
        return None

    def mark_recommendation_accepted(
        self, user_id: str, recommendation_id: str
    ) -> dict[str, Any] | None:
        found = self.find_recommendation(user_id, recommendation_id)
        if found is None:
            return None
        insight, recommendation = found
        recommendation["accepted"] = True
        self.table.put_item(Item=_decimal_safe(insight))
        return recommendation


def get_insight_repository() -> DynamoInsightRepository:
    return DynamoInsightRepository()
