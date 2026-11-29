import os
import uuid
from datetime import UTC, date, datetime
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from shared.auth import AuthenticatedUser, require_user
from shared.database.models import Activity, ActivityLog
from shared.database.session import get_db
from shared.web import configure_cors

from .events import ActivityEventPublisher, get_event_publisher

app = FastAPI(
    title="Activityual Tracking Service",
    version="0.1.0",
    description="Done/Missed activity history for Activityual.",
)
configure_cors(app)


class ActivityLogResponse(BaseModel):
    id: uuid.UUID
    activity_id: uuid.UUID = Field(serialization_alias="activityId")
    user_id: uuid.UUID = Field(serialization_alias="userId")
    activity_date: date = Field(serialization_alias="activityDate")
    status: Literal["Done", "Missed"]
    completed_at: datetime | None = Field(serialization_alias="completedAt")
    created_at: datetime = Field(serialization_alias="createdAt")
    updated_at: datetime = Field(serialization_alias="updatedAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[AuthenticatedUser, Depends(require_user)]
Publisher = Annotated[ActivityEventPublisher, Depends(get_event_publisher)]


def application_today() -> date:
    timezone = ZoneInfo(os.getenv("RECOMMENDATION_TIMEZONE", "UTC"))
    return datetime.now(timezone).date()


def get_owned_activity(
    activity_id: uuid.UUID, user: AuthenticatedUser, db: Session
) -> Activity:
    activity = db.scalar(
        select(Activity).where(Activity.id == activity_id, Activity.user_id == user.id)
    )
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


def validate_tracking_date(activity: Activity, activity_date: date) -> None:
    if activity.frequency == "Weekdays" and activity_date.weekday() >= 5:
        raise HTTPException(
            status_code=422,
            detail="Weekdays activities can only be tracked Monday through Friday",
        )


async def set_status(
    *,
    activity_id: uuid.UUID,
    activity_date: date,
    status: Literal["Done", "Missed"],
    user: AuthenticatedUser,
    db: Session,
    publisher: ActivityEventPublisher,
) -> ActivityLog:
    activity = get_owned_activity(activity_id, user, db)
    if activity_date > application_today():
        raise HTTPException(status_code=422, detail="Future activity dates are not allowed")
    validate_tracking_date(activity, activity_date)
    activity_log = db.scalar(
        select(ActivityLog).where(
            ActivityLog.activity_id == activity_id,
            ActivityLog.user_id == user.id,
            ActivityLog.activity_date == activity_date,
        )
    )
    changed = activity_log is None or activity_log.status != status
    if activity_log is None:
        activity_log = ActivityLog(
            activity_id=activity_id,
            user_id=user.id,
            activity_date=activity_date,
            status=status,
        )
        db.add(activity_log)
    if changed:
        activity_log.status = status
        activity_log.completed_at = datetime.now(UTC) if status == "Done" else None
        db.commit()
        db.refresh(activity_log)
    await publisher.publish_status_changed(
        activity_id=activity_id,
        user_id=user.id,
        activity_date=activity_date,
        status=activity_log.status,
        completed_at=activity_log.completed_at,
    )
    return activity_log


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/tracking", response_model=list[ActivityLogResponse])
def tracking_history(
    user: CurrentUser,
    db: DbSession,
    activity_id: uuid.UUID | None = Query(default=None, alias="activityId"),
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
) -> list[ActivityLog]:
    if from_date and to_date and from_date > to_date:
        raise HTTPException(status_code=422, detail="'from' must not be after 'to'")
    query = select(ActivityLog).where(ActivityLog.user_id == user.id)
    if activity_id:
        query = query.where(ActivityLog.activity_id == activity_id)
    if from_date:
        query = query.where(ActivityLog.activity_date >= from_date)
    if to_date:
        query = query.where(ActivityLog.activity_date <= to_date)
    return list(db.scalars(query.order_by(ActivityLog.activity_date.desc())))


@app.put("/api/tracking/{activity_id}/{activity_date}/done", response_model=ActivityLogResponse)
async def mark_done(
    activity_id: uuid.UUID,
    activity_date: date,
    user: CurrentUser,
    db: DbSession,
    publisher: Publisher,
) -> ActivityLog:
    return await set_status(
        activity_id=activity_id,
        activity_date=activity_date,
        status="Done",
        user=user,
        db=db,
        publisher=publisher,
    )


@app.put("/api/tracking/{activity_id}/{activity_date}/missed", response_model=ActivityLogResponse)
async def mark_missed(
    activity_id: uuid.UUID,
    activity_date: date,
    user: CurrentUser,
    db: DbSession,
    publisher: Publisher,
) -> ActivityLog:
    return await set_status(
        activity_id=activity_id,
        activity_date=activity_date,
        status="Missed",
        user=user,
        db=db,
        publisher=publisher,
    )
