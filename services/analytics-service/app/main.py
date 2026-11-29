import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from activity_processor.repository import DynamoInsightRepository, get_insight_repository
from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict, Field

from shared.auth import AuthenticatedUser, require_user
from shared.web import configure_cors

app = FastAPI(
    title="Activityual Analytics Service",
    version="0.2.0",
    description="Read precomputed Activityual analytics from DynamoDB.",
)
configure_cors(app)


class AnalyticsResponse(BaseModel):
    activity_id: uuid.UUID = Field(serialization_alias="activityId")
    current_streak: int = Field(serialization_alias="currentStreak")
    completion_rate: float = Field(serialization_alias="completionRate")
    missed_count: int = Field(serialization_alias="missedCount")
    updated_at: datetime = Field(serialization_alias="updatedAt")

    model_config = ConfigDict(populate_by_name=True)


CurrentUser = Annotated[AuthenticatedUser, Depends(require_user)]
Repository = Annotated[DynamoInsightRepository, Depends(get_insight_repository)]


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/analytics", response_model=list[AnalyticsResponse])
def get_analytics(user: CurrentUser, repository: Repository) -> list[AnalyticsResponse]:
    results = []
    for insight in repository.list_user_insights(str(user.id)):
        analytics = insight.get("analytics", {})
        results.append(
            AnalyticsResponse(
                activity_id=insight["activityId"],
                current_streak=analytics.get("currentStreak", 0),
                completion_rate=float(analytics.get("completionRate", Decimal("0"))),
                missed_count=analytics.get("missedCount", 0),
                updated_at=insight["updatedAt"],
            )
        )
    return results
