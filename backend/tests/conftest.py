# Harvest Backend Tests
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def test_app():
    app = create_app(testing=True)
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
