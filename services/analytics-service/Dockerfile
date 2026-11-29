FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
WORKDIR /app
COPY pyproject.toml ./
COPY shared ./shared
COPY functions/activity-processor ./functions/activity-processor
RUN pip install --no-cache-dir .
COPY scripts ./scripts
COPY services/analytics-service/app ./app
EXPOSE 5004
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5004"]
