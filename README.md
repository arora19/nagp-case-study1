# Activityual

## Overview

Activityual is a personal activity and habit tracker built as five FastAPI microservices with a
SvelteKit web application. Users can create an account, manage activities, record Done or Missed
occurrences, review analytics, and accept rule-based timing and frequency recommendations.

## Features

- Registration, bcrypt password hashing, JWT login, and user-owned data
- Activity create, read, update, and delete operations
- Daily, Weekdays, and Weekly schedules
- Current and historical Done/Missed tracking with one record per activity and date
- Current streak, completion rate, and explicit missed-count analytics
- Rule-based timing and frequency recommendations with repeatable acceptance
- Responsive SvelteKit interface with reusable Lit `activity-card` and `streak-badge` components
- Loading, error, success, and empty states for the complete user workflow

## Technology Stack

- Python 3.12, FastAPI, Pydantic, SQLAlchemy, and Alembic
- PostgreSQL for users, activities, and tracking history
- DynamoDB for derived analytics and recommendations
- Amazon EventBridge event publishing and AWS Lambda processors
- SvelteKit, Svelte 5, TypeScript, and Lit
- Docker Compose for the local application

## Local Architecture

```
SvelteKit frontend
  |----> Auth Service (5001) ---------+
  |----> Activity Service (5002) -----+----> PostgreSQL (5432)
  |----> Tracking Service (5003) -----+
  |              |
  |              v
  |     ActivityStatusChanged
  |              |
  |              v
  |     Local Publisher / EventBridge
  |              |
  |              v
  |     Activity Processor / Lambda
  |              |---- reads PostgreSQL
  |              v
  |     DynamoDB / DynamoDB Local (8000)
  |              |----> Analytics Service (5004)
  |              +----> Recommendation Service (5005)
```

PostgreSQL is the source of truth. DynamoDB contains only derived insights. Each service validates
the JWT locally and derives ownership from its authenticated user rather than accepting a user ID
from the client.

## Deployed AWS Architecture

The deployed application uses API Gateway HTTP API as its public HTTPS entry point. The default
route invokes a frontend Lambda that reads the static SvelteKit build from a private S3 bucket.
`/api/*` requests cross an API Gateway VPC link to an internal Application Load Balancer, which
routes by path to the five ECS Fargate services in private application subnets.

RDS PostgreSQL stores relational application data. DynamoDB stores derived analytics and
recommendation state. Tracking publishes `ActivityStatusChanged` events to a custom EventBridge
bus, which invokes the activity processor Lambda. CloudWatch provides centralized logs, native
service metrics, a dashboard, and alarms, while Application Auto Scaling manages ECS task counts.

The VPC spans two Availability Zones and contains two public, two private application, and two
isolated database subnets. See the [AWS architecture documentation](docs/architecture/README.md)
for the complete request flow, networking, security boundaries, and implementation limitations.

![Activityual AWS architecture](docs/architecture/activityual-aws-architecture.svg)

The diagram is also available as an editable
[draw.io source](docs/architecture/activityual-aws-architecture.drawio).

## Microservices

| Service | Port | Responsibility |
|---|---:|---|
| Authentication | 5001 | Registration and JWT login |
| Activity | 5002 | User-owned activity CRUD and insight lifecycle updates |
| Tracking | 5003 | Tracking history and Done/Missed upserts |
| Analytics | 5004 | Authenticated reads of precomputed analytics |
| Recommendation | 5005 | Timing/frequency recommendation reads and acceptance |

The Activity API supports `GET/POST /api/activities` and
`GET/PUT/DELETE /api/activities/{id}`. Tracking supports `GET /api/tracking` with optional
`activityId`, `from`, and `to` filters, plus
`PUT /api/tracking/{activityId}/{date}/done|missed`. Analytics uses `GET /api/analytics`, and
recommendations use `GET /api/recommendations` and `POST /api/recommendations/{id}/accept`.

## Event-Driven Processing

Tracking commits PostgreSQL before publishing `ActivityStatusChanged`. A same-status request
republishes the persisted state without creating another record or changing a Done timestamp, so a
client can retry an event-publication failure.

`EVENT_PUBLISHER_MODE=local` invokes the processor in the Tracking process. The `eventbridge` mode
uses `PutEvents` with source `activityual.tracking`, detail type `ActivityStatusChanged`, and the
configured `EVENT_BUS_NAME`. The processor entry point,
`activity_processor.handler.lambda_handler`, accepts either an EventBridge envelope or the event
detail directly.

Activity frequency changes recalculate derived insight. Deleting an activity removes its insight,
and a delayed event cannot recreate insight for an activity that no longer exists.

## Database Design

Alembic owns the shared PostgreSQL schema. UUID primary keys identify users, activities, and
activity logs. The activity-log uniqueness constraint permits one status per activity and date;
foreign keys cascade activity deletion to its tracking history.

DynamoDB uses one `ActivityualInsights` table:

```
PK = USER#{user_id}
SK = ACTIVITY#{activity_id}
```

Each item contains the activity analytics, rule-based recommendations, and an update time.
Complete tracking history is not copied into DynamoDB.

## Local Setup

Requirement: Docker with Compose v2.

```
git clone <repository-url>
cd nagp-case-study1
cp .env.example .env
docker compose up --build
```

Compose starts PostgreSQL and DynamoDB Local, runs `alembic upgrade head`, creates the DynamoDB
table, starts all five services, builds the static frontend, and serves it at
<http://localhost:5173>. Stop the stack without deleting the PostgreSQL volume with:

```
docker compose down
```

For frontend development with live reload, Node.js can be used separately:

```
cd frontend/activityual-web
corepack enable
pnpm install
pnpm dev
```

The frontend API origins come from `PUBLIC_*_API_URL`; their local defaults are ports 5001 through
5005. A value of `same-origin` produces relative API requests for the deployed API Gateway URL.
Backend CORS uses the origin list in `FRONTEND_ORIGINS`.

Build the static frontend with `pnpm build`. Output is written to
`frontend/activityual-web/build/`; static hosting must use `index.html` as the fallback for direct
SPA routes. Public API URLs are embedded at build time.

## API Documentation

- Auth: <http://localhost:5001/docs>
- Activity: <http://localhost:5002/docs>
- Tracking: <http://localhost:5003/docs>
- Analytics: <http://localhost:5004/docs>
- Recommendation: <http://localhost:5005/docs>

Each service also exposes `/openapi.json` and `/health`. Use the Auth login token in the Swagger
**Authorize** dialog for protected endpoints.

## Analytics and Recommendation Rules

The evaluation date is the latest recorded date for an activity.

- Daily streaks walk backward through consecutive Done calendar dates.
- Weekdays streaks use the same rule while skipping Saturday and Sunday. The Tracking API rejects
  new Weekdays updates on weekends.
- Weekly streaks count consecutive calendar weeks containing at least one Done record. Weekly
  activities may be tracked on any day in the week.
- Daily and Weekdays completion rates use at most 30 eligible dates. Weekly rates use at most five
  calendar weeks. A window starts at activity creation or at the earliest intentional backfill.
- Missed count includes only explicit Missed records in the matching window.

Timing recommendations require at least three Done records with completion timestamps. The
processor converts UTC timestamps into `RECOMMENDATION_TIMEZONE`, calculates a midnight-safe
median, and rounds to the nearest 15 minutes. Recommendation IDs are deterministic for the
activity and recommended time, preserving acceptance when the same insight is recalculated.

A Daily activity receives a Weekdays recommendation after at least three explicit weekday Done
records, no weekend Done records, and an explicit weekend Missed record. Accepting it changes the
activity frequency to Weekdays and immediately recalculates analytics. No frequency recommendation
is inferred from missing records.

## User Walkthrough

1. Register at `/register`, then log in.
2. Create a Daily, Weekdays, or Weekly activity on `/activities`.
3. On `/dashboard`, select today or a historical date and mark an eligible activity Done or Missed.
4. Record at least three Done occurrences to generate a timing recommendation. For a simple
   frequency example, record three weekday Done occurrences and one weekend Missed occurrence on a
   Daily activity.
5. Review current streak, completion rate, and missed occurrences on `/analytics`.
6. Accept a recommendation and follow **View updated activity** to confirm the preferred time or
   frequency.
7. Edit or delete an activity, then log out and confirm protected routes return to Login.

## Build Validation

```
cd frontend/activityual-web
corepack enable
pnpm install --frozen-lockfile
pnpm check
pnpm build
```

Validate the Compose configuration with `docker compose config --quiet`.

## Component Documentation

- [Frontend](frontend/activityual-web/README.md)
- [Activity processor](functions/activity-processor/README.md)
- [Frontend handler](functions/frontend-handler/README.md)
- [Analytics service](services/analytics-service/README.md)
- [Recommendation service](services/recommendation-service/README.md)
- [AWS architecture](docs/architecture/README.md)
