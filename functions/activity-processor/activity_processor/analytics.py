from datetime import date, datetime, timedelta
from typing import Protocol


class ActivityLike(Protocol):
    frequency: str
    created_at: datetime


class LogLike(Protocol):
    activity_date: date
    status: str


def _scheduled_dates(frequency: str, start_date: date, end_date: date) -> list[date]:
    if start_date > end_date:
        return []
    days = (end_date - start_date).days + 1
    dates = [end_date - timedelta(days=offset) for offset in range(days)]
    if frequency == "Weekdays":
        dates = [day for day in dates if day.weekday() < 5]
    return dates


def _daily_or_weekday_streak(
    frequency: str, logs: list[LogLike], start_date: date, end_date: date
) -> int:
    done_dates = {log.activity_date for log in logs if log.status == "Done"}
    streak = 0
    cursor = end_date
    while cursor >= start_date:
        if frequency == "Weekdays" and cursor.weekday() >= 5:
            cursor -= timedelta(days=1)
            continue
        if cursor not in done_dates:
            return streak
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _weekly_metrics(
    logs: list[LogLike], start_date: date, end_date: date
) -> tuple[int, float, int]:
    current_week = end_date - timedelta(days=end_date.weekday())
    first_week = start_date - timedelta(days=start_date.weekday())
    evaluated_weeks = [
        week
        for offset in range(5)
        if (week := current_week - timedelta(weeks=offset)) >= first_week
    ]
    if not evaluated_weeks:
        return 0, 0.0, 0
    done_weeks = {
        log.activity_date - timedelta(days=log.activity_date.weekday())
        for log in logs
        if log.status == "Done"
    }

    streak = 0
    for week in evaluated_weeks:
        if week not in done_weeks:
            break
        streak += 1

    window_start = max(start_date, evaluated_weeks[-1])
    window_logs = [log for log in logs if window_start <= log.activity_date <= end_date]
    completed = len(done_weeks.intersection(evaluated_weeks))
    completion_rate = round(completed / len(evaluated_weeks) * 100, 1)
    missed_count = sum(log.status == "Missed" for log in window_logs)
    return streak, completion_rate, missed_count


def calculate_analytics(
    activity: ActivityLike,
    logs: list[LogLike],
    reference_date: date | None = None,
) -> dict[str, int | float]:
    """Calculate activity analytics."""
    if reference_date is None:
        reference_date = max((log.activity_date for log in logs), default=date.today())

    created_date = activity.created_at.date()
    historical_dates = [log.activity_date for log in logs if log.activity_date <= reference_date]
    effective_start = min([created_date, *historical_dates])

    if activity.frequency == "Weekly":
        start_date = max(effective_start, reference_date - timedelta(weeks=4))
        streak, completion_rate, missed_count = _weekly_metrics(
            logs, start_date, reference_date
        )
    else:
        start_date = max(effective_start, reference_date - timedelta(days=29))
        scheduled_dates = _scheduled_dates(activity.frequency, start_date, reference_date)
        scheduled_set = set(scheduled_dates)
        done_count = len(
            {
                log.activity_date
                for log in logs
                if log.status == "Done" and log.activity_date in scheduled_set
            }
        )
        completion_rate = (
            round(done_count / len(scheduled_dates) * 100, 1) if scheduled_dates else 0.0
        )
        missed_count = sum(
            log.status == "Missed" and log.activity_date in scheduled_set
            for log in logs
        )
        streak = _daily_or_weekday_streak(
            activity.frequency, logs, start_date, reference_date
        )

    return {
        "currentStreak": streak,
        "completionRate": completion_rate,
        "missedCount": missed_count,
    }
