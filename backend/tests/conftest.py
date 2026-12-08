"""Offline SQLite StaticPool pytest fixtures for AutoContent backend tests."""

from collections.abc import Generator
import os
from pathlib import Path
import tempfile

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["APP_ENV"] = "test"
os.environ["DEMO_MODE"] = "true"
os.environ["DEMO_FORCE_MOCK"] = "true"
os.environ["AUTO_CREATE_TABLES"] = "false"

from app.core.config import clear_settings_cache
from app.core.database import Base, get_db
from app.core.rate_limit import ai_ip_limiter, image_tools_ip_limiter
from app.main import create_app


@pytest.fixture()
def test_media_dir() -> Generator[Path, None, None]:
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["MEDIA_ROOT"] = tmp
        clear_settings_cache()
        yield Path(tmp)


@pytest.fixture()
def db_session_factory(test_media_dir: Path):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    try:
        yield TestingSession
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session_factory) -> Generator[TestClient, None, None]:
    ai_ip_limiter.reset()
    image_tools_ip_limiter.reset()
    app = create_app()

    def _override_get_db() -> Generator[Session, None, None]:
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as tc:
        # Bootstrap guest session once so subsequent calls share a deterministic session header
        r = tc.post("/api/v1/demo/session")
        assert r.status_code == 200
        token = r.json()["session_token"]
        tc.headers.update({"X-Demo-Session": token})
        yield tc
