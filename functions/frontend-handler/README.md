# Frontend handler

The frontend handler serves the static SvelteKit build from a private S3 bucket through the API
Gateway HTTP API default route. It supports `GET` and `HEAD`, preserves static asset paths and S3
content metadata, returns binary files with base64 encoding, and maps extensionless SPA routes to
`index.html`.

`FRONTEND_BUCKET_NAME` is the only application environment variable. The Lambda execution role
requires read access to the frontend bucket and CloudWatch logging permissions. The function runs
outside the VPC because S3 is accessed through its AWS service endpoint; API traffic reaches the
backend separately through the API Gateway VPC link.
