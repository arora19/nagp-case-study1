import uuid
from datetime import time
from typing import Annotated, Any, Literal

from activity_processor.handler import process_activity_status_changed
from activity_processor.repository import DynamoInsightRepository, get_insight_repository
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from shared.auth import AuthenticatedUser, require_user
from shared.database.models import Activity
from shared.database.session import get_db
from shared.web import configure_cors

app = FastAPI(
    title="Activityual Recommendation Service",
    version="0.2.0",
    description="Read and accept Activityual timing and frequency recommendations.",
)
configure_cors(app)


class RecommendationResponse(BaseModel):
    id: uuid.UUID
    activity_id: uuid.UUID = Field(serialization_alias="activityId")
    type: Literal["Timing", "Frequency"]
    message: str
    recommended_time: str | None = Field(default=None, serialization_alias="recommendedTime")
    recommended_frequency: Literal["Daily", "Weekdays", "Weekly"] | None = Field(
        default=None, serialization_alias="recommendedFrequency"
    )
    accepted: bool

    model_config = ConfigDict(populate_by_name=True)


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[AuthenticatedUser, Depends(require_user)]
Repository = Annotated[DynamoInsightRepository, Depends(get_insight_repository)]


def response_from_item(activity_id: str, item: dict[str, Any]) -> RecommendationResponse:
    return RecommendationResponse(
        id=item["id"],
        activity_id=activity_id,
        type=item["type"],
        message=item["message"],
        recommended_time=item.get("recommendedTime"),
        recommended_frequency=item.get("recommendedFrequency"),
        accepted=item.get("accepted", False),
    )


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/recommendations", response_model=list[RecommendationResponse])
def get_recommendations(user: CurrentUser, repository: Repository) -> list[RecommendationResponse]:
    results = []
    for insight in repository.list_user_insights(str(user.id)):
        results.extend(
            response_from_item(insight["activityId"], item)
            for item in insight.get("recommendations", [])
        )
    return results


@app.post(
    "/api/recommendations/{recommendation_id}/accept",
    response_model=RecommendationResponse,
)
def accept_recommendation(
    recommendation_id: uuid.UUID,
    user: CurrentUser,
    db: DbSession,
    repository: Repository,
) -> RecommendationResponse:
    found = repository.find_recommendation(str(user.id), str(recommendation_id))
    if found is None:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    insight, recommendation = found
    activity_id = uuid.UUID(insight["activityId"])
    activity = db.scalar(
        select(Activity).where(Activity.id == activity_id, Activity.user_id == user.id)
    )
    if activity is None:
        raise HTTPException(status_code=404, detail="Recommendation activity not found")

    if recommendation["type"] == "Timing":
        activity.preferred_time = time.fromisoformat(recommendation["recommendedTime"])
    elif recommendation["type"] == "Frequency":
        activity.frequency = recommendation["recommendedFrequency"]
    else:
        raise HTTPException(status_code=422, detail="Unsupported recommendation type")
    db.commit()
    db.refresh(activity)

    accepted = repository.mark_recommendation_accepted(str(user.id), str(recommendation_id))
    if accepted is None:
        raise HTTPException(status_code=500, detail="Recommendation could not be updated")
    if recommendation["type"] == "Frequency":
        process_activity_status_changed(
            {"userId": str(user.id), "activityId": str(activity_id)},
            db=db,
            repository=repository,
        )
    return response_from_item(str(activity_id), accepted)
