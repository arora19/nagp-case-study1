import math
import os
import statistics
import uuid
from datetime import UTC, date, datetime
from typing import Protocol
from zoneinfo import ZoneInfo


class CompletedLogLike(Protocol):
    activity_date: date
    status: str
    completed_at: datetime | None


def calculate_timing_recommendation(
    activity_id: uuid.UUID,
    logs: list[CompletedLogLike],
    timezone_name: str | None = None,
) -> dict[str, str | bool] | None:
    timezone = ZoneInfo(timezone_name or os.getenv("RECOMMENDATION_TIMEZONE", "UTC"))
    completion_minutes = sorted(
        local_time.hour * 60 + local_time.minute
        for log in logs
        if log.status == "Done" and log.completed_at is not None
        for local_time in [
            (
                log.completed_at.replace(tzinfo=UTC)
                if log.completed_at.tzinfo is None
                else log.completed_at
            ).astimezone(timezone)
        ]
    )
    if len(completion_minutes) < 3:
        return None

    gaps = [
        (completion_minutes[(index + 1) % len(completion_minutes)] - minute) % (24 * 60)
        for index, minute in enumerate(completion_minutes)
    ]
    cut_index = (max(range(len(gaps)), key=gaps.__getitem__) + 1) % len(completion_minutes)
    unwrapped = completion_minutes[cut_index:] + [
        minute + 24 * 60 for minute in completion_minutes[:cut_index]
    ]
    median_minutes = statistics.median(unwrapped)
    typical_minutes = (math.floor(median_minutes / 15 + 0.5) * 15) % (24 * 60)
    recommended_time = f"{typical_minutes // 60:02d}:{typical_minutes % 60:02d}"
    recommendation_id = uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"activityual:{activity_id}:timing:{recommended_time}",
    )
    return {
        "id": str(recommendation_id),
        "type": "Timing",
        "recommendedTime": recommended_time,
        "message": f"You usually complete this activity around {recommended_time}.",
        "accepted": False,
    }


def calculate_frequency_recommendation(
    activity_id: uuid.UUID,
    current_frequency: str,
    logs: list[CompletedLogLike],
) -> dict[str, str | bool] | None:
    done_dates = {log.activity_date for log in logs if log.status == "Done"}
    missed_weekend = any(
        log.status == "Missed" and log.activity_date.weekday() >= 5 for log in logs
    )
    if (
        current_frequency != "Daily"
        or len(done_dates) < 3
        or any(day.weekday() >= 5 for day in done_dates)
        or not missed_weekend
    ):
        return None

    recommended_frequency = "Weekdays"
    recommendation_id = uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"activityual:{activity_id}:frequency:{recommended_frequency}",
    )
    return {
        "id": str(recommendation_id),
        "type": "Frequency",
        "recommendedFrequency": recommended_frequency,
        "message": "Your tracking pattern fits a Weekdays schedule.",
        "accepted": False,
    }
