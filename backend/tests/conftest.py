# Harvest Backend Tests
import pytest

from app import create_app
from app.extensions import db

# Creates an isolated Flask application for automated
# testing and releases database resources afterward.

@pytest.fixture
def test_app():
    app = create_app(testing=True)

    # Provides the test application to pytest before
    # performing database session and engine cleanup.

    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
