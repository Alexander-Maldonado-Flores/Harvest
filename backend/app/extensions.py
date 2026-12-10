from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine


# Creates a shared SQLAlchemy extension that can be initialized
# and reused throughout the backend.

db = SQLAlchemy()

# Automatically runs when a new database connection is established
# to enforce SQLite foreign key constraints.

@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):

    # Ensures that SQLite-specific commands are only executed on
    # SQLite connections.

    if dbapi_connection.__class__.__module__.startswith("sqlite3"):

        # Enables foreign key enforcement to protect relationships
        # between database records.

        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()