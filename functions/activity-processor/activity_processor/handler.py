import json
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from activity_processor.analytics import calculate_analytics
from activity_processor.database import create_session
from activity_processor.recommendations import (
    calculate_frequency_recommendation,
    calculate_timing_recommendation,
)
from activity_processor.repository import DynamoInsightRepository, get_insight_repository
from shared.database.models import Activity, ActivityLog


def process_activity_status_changed(
    event: dict[str, Any],
    *,
    db: Session | None = None,
    repository: DynamoInsightRepository | None = None,
) -> dict[str, Any]:
    owns_session = db is None
    db = db or create_session()
    repository = repository or get_insight_repository()
    try:
        user_id = uuid.UUID(event["userId"])
        activity_id = uuid.UUID(event["activityId"])
        activity = db.scalar(
            select(Activity).where(Activity.id == activity_id, Activity.user_id == user_id)
        )
        if activity is None:
            raise ValueError("Activity does not exist or does not belong to the event user")

        logs = list(
            db.scalars(
                select(ActivityLog)
                .where(ActivityLog.activity_id == activity_id, ActivityLog.user_id == user_id)
                .order_by(ActivityLog.activity_date)
            )
        )
        reference_date = max((log.activity_date for log in logs), default=None)
        analytics = calculate_analytics(activity, logs, reference_date)
        recommendations = [
            recommendation
            for recommendation in (
                calculate_timing_recommendation(activity_id, logs),
                calculate_frequency_recommendation(activity_id, activity.frequency, logs),
            )
            if recommendation is not None
        ]

        existing = repository.get_insight(str(user_id), str(activity_id))
        if existing:
            existing_by_id = {item["id"]: item for item in existing.get("recommendations", [])}
            for recommendation in recommendations:
                previous = existing_by_id.get(recommendation["id"])
                if previous:
                    recommendation["accepted"] = bool(previous.get("accepted", False))
            generated_ids = {item["id"] for item in recommendations}
            recommendations.extend(
                item
                for item in existing_by_id.values()
                if item.get("accepted")
                and item.get("type") == "Frequency"
                and item.get("recommendedFrequency") == activity.frequency
                and item["id"] not in generated_ids
            )

        insight = {
            "userId": str(user_id),
            "activityId": str(activity_id),
            "analytics": analytics,
            "recommendations": recommendations,
            "updatedAt": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        repository.put_insight(insight)
        return insight
    finally:
        if owns_session:
            db.close()


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    detail = event.get("detail", event)
    if isinstance(detail, str):
        detail = json.loads(detail)
    insight = process_activity_status_changed(detail)
    return {"statusCode": 200, "body": json.dumps(insight)}
