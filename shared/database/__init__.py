from shared.database.base import Base

__all__ = ["Base", "get_db"]


def __getattr__(name: str):
    if name == "get_db":
        from shared.database.session import get_db

        return get_db
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
