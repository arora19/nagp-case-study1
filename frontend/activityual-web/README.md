# Activityual Web

SvelteKit, Svelte 5, TypeScript, and Lit frontend for the five Activityual services. The application
contains `/register`, `/login`, `/dashboard`, `/activities`, `/analytics`, and `/recommendations`.

## Run locally

From the repository root, Docker Compose builds and runs the complete application, including this
static frontend at <http://localhost:5173>:

```
cp .env.example .env
docker compose up --build
```

For frontend development with live reload, start the backend and then run in this directory:

```
corepack enable
pnpm install
pnpm dev
```

Copy `.env.example` to `.env` only when overriding the default
`PUBLIC_*_API_URL` values.

## Validate and build

```
pnpm check
pnpm build
```

The static adapter writes production output to `build/`. Configure static hosting to return
`index.html` for direct routes such as `/analytics`. API URLs are embedded from the `PUBLIC_*`
variables at build time; no Node.js production server is required. Set all five values to
`same-origin` for the deployed API Gateway build, while local Compose continues to use the five
explicit localhost service URLs.

In AWS, API Gateway invokes the frontend handler Lambda for application routes. The handler reads
the static build from the private S3 frontend bucket and returns `index.html` for extensionless SPA
routes.

The shared layout protects authenticated routes and loads the Lit `activity-card` and
`streak-badge` elements. The auth store retains the JWT and expiration in browser local storage and
clears them on logout, expiration, or a protected API response with HTTP 401.
