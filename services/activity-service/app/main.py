import uuid
from datetime import datetime, time
from typing import Annotated, Literal

from activity_processor.handler import process_activity_status_changed
from activity_processor.repository import DynamoInsightRepository, get_insight_repository
from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from shared.auth import AuthenticatedUser, require_user
from shared.database.models import Activity
from shared.database.session import get_db
from shared.web import configure_cors

app = FastAPI(
    title="Activityual Activity Service",
    version="0.1.0",
    description="User-owned activity management for Activityual.",
)
configure_cors(app)

Frequency = Literal["Daily", "Weekdays", "Weekly"]


def to_camel(field_name: str) -> str:
    first, *rest = field_name.split("_")
    return first + "".join(word.title() for word in rest)


class ActivityInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    frequency: Frequency
    preferred_time: time | None = None
    notes: str | None = None

    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)

    @field_validator("name", "category")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class ActivityResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID = Field(serialization_alias="userId")
    name: str
    category: str
    frequency: Frequency
    preferred_time: Annotated[time | None, Field(serialization_alias="preferredTime")]
    notes: str | None
    created_at: datetime = Field(serialization_alias="createdAt")
    updated_at: datetime = Field(serialization_alias="updatedAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[AuthenticatedUser, Depends(require_user)]
Repository = Annotated[DynamoInsightRepository, Depends(get_insight_repository)]


def owned_activity(activity_id: uuid.UUID, user: AuthenticatedUser, db: Session) -> Activity:
    activity = db.scalar(
        select(Activity).where(Activity.id == activity_id, Activity.user_id == user.id)
    )
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/activities", response_model=list[ActivityResponse])
def list_activities(user: CurrentUser, db: DbSession) -> list[Activity]:
    return list(
        db.scalars(
            select(Activity).where(Activity.user_id == user.id).order_by(Activity.created_at.desc())
        )
    )


@app.get("/api/activities/{activity_id}", response_model=ActivityResponse)
def get_activity(activity_id: uuid.UUID, user: CurrentUser, db: DbSession) -> Activity:
    return owned_activity(activity_id, user, db)


@app.post("/api/activities", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
def create_activity(payload: ActivityInput, user: CurrentUser, db: DbSession) -> Activity:
    activity = Activity(
        user_id=user.id,
        name=payload.name.strip(),
        category=payload.category.strip(),
        frequency=payload.frequency,
        preferred_time=payload.preferred_time,
        notes=payload.notes,
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@app.put("/api/activities/{activity_id}", response_model=ActivityResponse)
def update_activity(
    activity_id: uuid.UUID,
    payload: ActivityInput,
    user: CurrentUser,
    db: DbSession,
    repository: Repository,
) -> Activity:
    activity = owned_activity(activity_id, user, db)
    frequency_changed = activity.frequency != payload.frequency
    activity.name = payload.name.strip()
    activity.category = payload.category.strip()
    activity.frequency = payload.frequency
    activity.preferred_time = payload.preferred_time
    activity.notes = payload.notes
    db.commit()
    db.refresh(activity)
    if frequency_changed:
        process_activity_status_changed(
            {"userId": str(user.id), "activityId": str(activity.id)},
            db=db,
            repository=repository,
        )
    return activity


@app.delete("/api/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(
    activity_id: uuid.UUID,
    user: CurrentUser,
    db: DbSession,
    repository: Repository,
) -> Response:
    activity = owned_activity(activity_id, user, db)
    db.delete(activity)
    db.commit()
    repository.delete_insight(str(user.id), str(activity_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
