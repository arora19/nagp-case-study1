import os
from functools import lru_cache

import boto3
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

LOCAL_DATABASE_URL = (
    "postgresql+psycopg://activityual:"
    "activityual_dev_password@localhost:5432/activityual"
)


@lru_cache(maxsize=1)
def resolve_database_url() -> str:
    secret_arn = os.getenv("DATABASE_SECRET_ARN")
    if secret_arn:
        response = boto3.client("secretsmanager").get_secret_value(SecretId=secret_arn)
        database_url = response.get("SecretString")
        if not database_url:
            raise RuntimeError("Database secret does not contain a string value")
        return database_url

    return os.getenv("DATABASE_URL", LOCAL_DATABASE_URL)


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    return create_engine(resolve_database_url(), pool_pre_ping=True)


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,
    )


def create_session() -> Session:
    return get_session_factory()()
