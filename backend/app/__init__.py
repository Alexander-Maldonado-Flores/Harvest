# Harvest Backend
import os

from flask import Flask

from config import database_uri

from .extensions import db


def create_app(*, testing=False):
    app = Flask(__name__)
    app.config.update(
        TESTING=testing,
        SQLALCHEMY_DATABASE_URI=database_uri(testing),
    )
    if not testing:
        app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or None
    db.init_app(app)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
