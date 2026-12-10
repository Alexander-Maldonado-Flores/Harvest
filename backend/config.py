# Harvest Backend Configuration
import os

from sqlalchemy.engine import make_url

# Determines which database Harvest connects to based on the
# application's execution mode.

def database_uri(testing):

    # Uses a temporary in-memory database for testing to avoid
    # modifying existing financial records.

    if testing:
        return "sqlite:///:memory:"

    # Retrieves the database URL from the environment, defaulting
    # to the local Harvest database if none is provided.

    uri = os.environ.get("DATABASE_URL", "sqlite:///harvest.db")

    # Validates the database driver to ensure compatibility with
    # Harvest's SQLite architecture.

    if make_url(uri).drivername not in {"sqlite", "sqlite+pysqlite"}:
        raise ValueError("DATABASE_URL must use SQLite.")

    # Returns the validated database connection URL.
    return uri
