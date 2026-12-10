# Harvest Backend Tests
from hashlib import sha256

import pytest
from sqlalchemy import text
from sqlalchemy.engine import URL

from app import create_app
from app.extensions import db

# Verifies that the application starts in testing mode
# and returns a successful health check response.

def test_health(test_app):
    assert test_app.testing
    response = test_app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}

# Verifies the default development configuration
# when environment variable overrides are absent.

def test_development_defaults(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    app = create_app()
    assert not app.testing
    assert app.secret_key is None
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///harvest.db"

# Verifies that development database overrides work
# and that in-memory test databases remain isolated
# from persistent development data.

def test_sqlite_override_and_isolation(test_app, monkeypatch, tmp_path):
    path = tmp_path / "synthetic-dev.db"
    uri = URL.create("sqlite", database=str(path)).render_as_string(hide_password=False)
    monkeypatch.setenv("DATABASE_URL", uri)
    monkeypatch.setenv("SECRET_KEY", "synthetic-test-example")
    development_app = create_app()
    assert development_app.secret_key == "synthetic-test-example"
    with development_app.app_context():
        assert db.engine.url == URL.create("sqlite", database=str(path))
        with db.engine.begin() as connection:
            connection.execute(text("CREATE TABLE synthetic (value INTEGER)"))
            connection.execute(text("INSERT INTO synthetic VALUES (42)"))
        db.engine.dispose()

    # Records the original database file hash to verify
    # that automated testing does not modify its contents.

    original_hash = sha256(path.read_bytes()).digest()

    isolated_app = create_app(testing=True)
    assert isolated_app.secret_key is None
    with isolated_app.app_context():
        engine = db.engine
        assert engine.url.database == ":memory:"
        try:
            with engine.begin() as connection:
                assert connection.scalar(text("SELECT 1")) == 1
                connection.execute(text("CREATE TABLE synthetic (value INTEGER)"))
                connection.execute(text("INSERT INTO synthetic VALUES (7)"))
                assert connection.scalar(text("SELECT value FROM synthetic")) == 7
        finally:
            engine.dispose()
        try:
            with engine.connect() as connection:
                assert connection.scalar(text("SELECT count(*) FROM sqlite_master WHERE name = 'synthetic'")) == 0
        finally:
            engine.dispose()
    with test_app.app_context(), db.engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM sqlite_master WHERE name = 'synthetic'")) == 0
    assert sha256(path.read_bytes()).digest() == original_hash

# Verifies that unsupported database engines
# are rejected during application initialization.

def test_other_database_engines_are_rejected(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql:///example")
    with pytest.raises(ValueError, match="must use SQLite"):
        create_app()
