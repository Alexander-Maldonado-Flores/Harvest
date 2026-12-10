# Harvest Backend

import os

from flask import Flask
from config import database_uri
from .extensions import db

# Create and configure the Flask application
# either for normal execution or for testing purposes.

def create_app(*, testing=False):

    app = Flask(__name__)

    # Configures the database connection and testing environment
    # before initializing SQLAlchemy.

    app.config.update(
        TESTING=testing,
        SQLALCHEMY_DATABASE_URI=database_uri(testing),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        DEMO_USER_ID=None
    )

    # Loads deployment-specific configuration from environment variables;
    # we're doing variables you know to not hardcode secrets in the source code.

    if not testing:

        app.config["SECRET_KEY"] = (
            os.environ.get("SECRET_KEY") or None
        )

        # Configure an explicit local demonstration identity.

        demo_user_id = os.environ.get("DEMO_USER_ID")

        if demo_user_id is not None:

            # Here we are rejecting invalid or improperly formatted
            # demo user Identifiers before converting them into ints
            # while at the same time ensuring that they are within SQLite's supported range.

            if (
                not demo_user_id.isascii()
                or not demo_user_id.isdecimal()
                or demo_user_id.startswith("0")
                or len(demo_user_id) > 19
            ):
                raise ValueError(
                    "DEMO_USER_ID must be a positive integer."
                )

            parsed_id = int(demo_user_id)

            if parsed_id > 9223372036854775807:
                raise ValueError(
                    "DEMO_USER_ID exceeds supported range."
                )

            app.config["DEMO_USER_ID"] = parsed_id

    # Associates the SQLAlchemy database extension with the
    # configured Flask application.

    db.init_app(app)

    # Registers database initialization commands.

    from app.database import init_app as init_database

    init_database(app)

    # Imports database models so SQLAlchemy can recognize
    # the table definitions.

    from . import models

    # Blueprints Organize API endpoints into separate modules
    # according to their financial responsibilities.

    from .routes.buckets import buckets_bp

    app.register_blueprint(buckets_bp)

    # Register account API routes.

    from .routes.accounts import accounts_bp

    app.register_blueprint(accounts_bp)

    # Register transaction API routes.

    from .routes.transactions import transactions_bp

    app.register_blueprint(transactions_bp)

    # Register allocation API routes.

    from .routes.allocations import allocations_bp

    app.register_blueprint(allocations_bp)

    # Register goal API routes.

    from .routes.goals import goals_bp

    app.register_blueprint(goals_bp)

    # Register calendar API routes.

    from .routes.calendar import calendar_bp

    app.register_blueprint(calendar_bp)

    # Register financial projection API routes.

    from .routes.projections import projections_bp

    app.register_blueprint(projections_bp)

    # Backend health endpoint just to see whether backend server is
    # responding.

    @app.get("/health")
    def health():

        return {"status": "ok"}

    return app