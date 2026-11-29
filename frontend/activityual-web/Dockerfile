FROM node:22-alpine AS build

RUN corepack enable
WORKDIR /app
COPY package.json pnpm-lock.yaml .npmrc ./
RUN pnpm install --frozen-lockfile
COPY . .

ARG PUBLIC_AUTH_API_URL=http://localhost:5001
ARG PUBLIC_ACTIVITY_API_URL=http://localhost:5002
ARG PUBLIC_TRACKING_API_URL=http://localhost:5003
ARG PUBLIC_ANALYTICS_API_URL=http://localhost:5004
ARG PUBLIC_RECOMMENDATION_API_URL=http://localhost:5005
ENV PUBLIC_AUTH_API_URL=$PUBLIC_AUTH_API_URL \
    PUBLIC_ACTIVITY_API_URL=$PUBLIC_ACTIVITY_API_URL \
    PUBLIC_TRACKING_API_URL=$PUBLIC_TRACKING_API_URL \
    PUBLIC_ANALYTICS_API_URL=$PUBLIC_ANALYTICS_API_URL \
    PUBLIC_RECOMMENDATION_API_URL=$PUBLIC_RECOMMENDATION_API_URL

RUN pnpm build

FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
