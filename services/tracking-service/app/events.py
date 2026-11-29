import asyncio
import json
import os
import uuid
from datetime import UTC, date, datetime
from typing import Any, Protocol

import boto3
from activity_processor.handler import process_activity_status_changed


class ActivityEventPublisher(Protocol):
    async def publish_status_changed(
        self,
        *,
        activity_id: uuid.UUID,
        user_id: uuid.UUID,
        activity_date: date,
        status: str,
        completed_at: datetime | None,
    ) -> None: ...


def activity_status_changed_event(
    *,
    activity_id: uuid.UUID,
    user_id: uuid.UUID,
    activity_date: date,
    status: str,
    completed_at: datetime | None,
) -> dict[str, Any]:
    if completed_at is not None:
        completed_at = (
            completed_at.replace(tzinfo=UTC)
            if completed_at.tzinfo is None
            else completed_at.astimezone(UTC)
        )
    return {
        "userId": str(user_id),
        "activityId": str(activity_id),
        "activityDate": activity_date.isoformat(),
        "status": status,
        "completedAt": (completed_at.isoformat().replace("+00:00", "Z") if completed_at else None),
    }


class NoOpActivityEventPublisher:
    async def publish_status_changed(self, **kwargs: Any) -> None:
        return None


class LocalActivityEventPublisher:
    def __init__(self, processor: Any = process_activity_status_changed) -> None:
        self.processor = processor

    async def publish_status_changed(self, **kwargs: Any) -> None:
        event = activity_status_changed_event(**kwargs)
        await asyncio.to_thread(self.processor, event)


class EventBridgeActivityEventPublisher:
    def __init__(
        self,
        *,
        event_bus_name: str | None = None,
        region_name: str | None = None,
        client: Any = None,
    ) -> None:
        self.event_bus_name = event_bus_name or os.getenv("EVENT_BUS_NAME", "default")
        self.client = client or boto3.client(
            "events", region_name=region_name or os.getenv("AWS_REGION", "ap-south-1")
        )

    async def publish_status_changed(self, **kwargs: Any) -> None:
        event = activity_status_changed_event(**kwargs)
        response = await asyncio.to_thread(
            self.client.put_events,
            Entries=[
                {
                    "Source": "activityual.tracking",
                    "DetailType": "ActivityStatusChanged",
                    "Detail": json.dumps(event),
                    "EventBusName": self.event_bus_name,
                }
            ],
        )
        if response.get("FailedEntryCount", 0):
            raise RuntimeError("EventBridge rejected ActivityStatusChanged")


def get_event_publisher() -> ActivityEventPublisher:
    mode = os.getenv("EVENT_PUBLISHER_MODE", "local").lower()
    if mode == "local":
        return LocalActivityEventPublisher()
    if mode == "eventbridge":
        return EventBridgeActivityEventPublisher()
    if mode == "noop":
        return NoOpActivityEventPublisher()
    raise RuntimeError(f"Unsupported EVENT_PUBLISHER_MODE: {mode}")
