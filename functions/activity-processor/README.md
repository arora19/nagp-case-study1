# Activity processor

The activity processor is shared by the local event publisher and the Lambda-compatible
`lambda_handler`. It queries PostgreSQL history, calculates current streak, completion rate,
explicit missed count, and rule-based timing and frequency recommendations, then writes the derived
insight to DynamoDB.

Locally, the processor uses `DATABASE_URL` and may be invoked directly by the tracking service.
In Lambda, `DATABASE_SECRET_ARN` takes precedence: the processor resolves the existing database URL
from Secrets Manager before creating its cached SQLAlchemy engine. Each invocation uses and closes
a fresh database session.

The deployed EventBridge rule matches source `activityual.tracking` and detail type
`ActivityStatusChanged`. The Lambda also requires `DYNAMODB_TABLE_NAME` and
`RECOMMENDATION_TIMEZONE`; AWS supplies its region and temporary role credentials.
