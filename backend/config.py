# Harvest Backend Configuration
import os

from sqlalchemy.engine import make_url


def database_uri(testing):
    if testing:
        return "sqlite:///:memory:"

    uri = os.environ.get("DATABASE_URL", "sqlite:///harvest.db")
    if make_url(uri).drivername not in {"sqlite", "sqlite+pysqlite"}:
        raise ValueError("DATABASE_URL must use SQLite.")
    return uri
