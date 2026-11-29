# Activityual AWS architecture

## Overview

Activityual is deployed in `ap-south-1` with API Gateway HTTP API as the single public HTTPS entry
point. The frontend is a static SvelteKit application stored in a private S3 bucket and served by a
Lambda function. Five FastAPI microservices run on ECS Fargate behind an internal Application Load
Balancer. PostgreSQL is the relational source of truth, while DynamoDB stores calculated analytics
and recommendation state.

![Activityual AWS architecture](activityual-aws-architecture.svg)

```
Browser
  |
  | HTTPS
  v
API Gateway HTTP API
  |-- default route --> Frontend Lambda --> Private S3 bucket
  |
  `-- /api/* --> VPC link --> Internal ALB --> ECS Fargate services
                                              |-- Auth
                                              |-- Activity
                                              |-- Tracking --> EventBridge --> Processor Lambda
                                              |-- Analytics                         |
                                              `-- Recommendation                    v
                                                     |                    PostgreSQL + DynamoDB
                                                     `----------------------------->
```

## Networking

The Activityual VPC spans two Availability Zones and contains six subnets:

- Two public subnets. The NAT Gateway resides in the first, and their route tables use the
  VPC-attached Internet Gateway.
- Two private application subnets for ECS tasks, the internal ALB, the API Gateway VPC link, and
  the VPC-attached activity processor Lambda.
- Two isolated database subnets for RDS PostgreSQL.

Public route tables send internet traffic to the Internet Gateway. Both private application route
tables use the NAT Gateway for controlled outbound access. Database route tables have no default
internet route. The database subnet network ACL and security groups provide an additional boundary
around PostgreSQL.

The API Gateway VPC-link security group can send HTTP only to the ALB security group. The ALB
accepts HTTP only from that VPC-link security group and routes to ECS task ports `5001` through
`5005`. ECS and processor-Lambda security groups can reach the database security group on the
PostgreSQL port. No ECS task receives a public IP address.

## Application services

Five immutable container images are stored in private ECR repositories and run as independent ECS
Fargate services:

| Path | Service | Port |
|---|---|---:|
| `/api/auth*` | Authentication | 5001 |
| `/api/activities*` | Activity | 5002 |
| `/api/tracking*` | Tracking | 5003 |
| `/api/analytics*` | Analytics | 5004 |
| `/api/recommendations*` | Recommendation | 5005 |

The internal ALB performs path-based routing and health checks on `/health`. Each service has a
minimum of one and maximum of two tasks, with target tracking configured for 70% CPU utilization.

## Data and asynchronous processing

RDS PostgreSQL 16 stores users, activities, and tracking records. It is private and reached only
through the database security group. Alembic owns the schema and migrations run as a one-off ECS
task before service deployment.

The `ActivityualInsights` DynamoDB table stores derived analytics, timing recommendations,
frequency recommendations, and recommendation acceptance state. It is not the source of truth for
tracking history.

After a tracking update commits to PostgreSQL, the tracking service publishes an
`ActivityStatusChanged` event to the custom EventBridge bus. The EventBridge rule invokes the
`activityual-processor` Lambda, which reads PostgreSQL history and writes the recalculated insight
to DynamoDB.

## Frontend and public request flow

The SvelteKit static build is stored in a private S3 bucket with public access blocked. The API
Gateway default route invokes `activityual-frontend`, which reads the requested asset from S3.
Extensionless paths return `index.html` so direct SPA navigation works. `/api` and `/api/{proxy+}`
are routed through the VPC link and internal ALB. Authorization headers, methods, query strings,
and bodies are forwarded to the microservices, where JWT validation remains authoritative.

## Identity, secrets, and monitoring

The ECS execution role retrieves container images, writes logs, and injects approved Secrets
Manager values. Component task roles grant only the DynamoDB or EventBridge operations required by
their service. Separate processor and frontend Lambda roles grant their database/DynamoDB or S3
access. Database and JWT configuration is stored in Secrets Manager rather than container images or
source code. RDS-managed master credentials are not used by the running services.

CloudWatch collects ECS, Lambda, API Gateway, ALB, EventBridge, RDS, and DynamoDB logs or native
metrics. The Activityual dashboard covers service CPU and memory, task counts, request volume,
latency, HTTP errors, unhealthy targets, Lambda activity, EventBridge failures, database load, and
DynamoDB throttling. Alarms cover API, target-health, Lambda, and EventBridge failure signals. Log
groups used by the application have short retention periods where configured.

## Architecture limitations

- Viewer HTTPS terminates at API Gateway. The VPC link, internal ALB, and ECS services communicate
  over private HTTP, so the deployment does not claim end-to-end TLS.
- The event pipeline has no queue, so queue-depth monitoring is not applicable. EventBridge
  invocation failures are monitored.
- Monitoring covers native AWS metrics and alarms. Custom failed-login and service restart-count
  metrics are not present.
