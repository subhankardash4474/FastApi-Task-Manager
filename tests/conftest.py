import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("ENVIRONMENT", "Development")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("JWT_EXPIRY_MINUTES", "60")
os.environ.setdefault("HASH_ALGORITHM", "bcrypt")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import taskmanager
from model import Base
from routers.authentication import dbcon as auth_dbcon
from routers.task import dbcon as task_dbcon
from services.auth_service import dbcon as service_dbcon

test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


def override_get_db():
    session = TestSession()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


taskmanager.dependency_overrides[auth_dbcon.get_db] = override_get_db
taskmanager.dependency_overrides[task_dbcon.get_db] = override_get_db
taskmanager.dependency_overrides[service_dbcon.get_db] = override_get_db


@pytest.fixture
def client():
    with TestClient(taskmanager) as c:
        yield c


@pytest.fixture
def auth_header(client):
    resp = client.post("/create-user", json={
        "username": "testuser",
        "useremail": "test@example.com",
        "password": "testpass123"
    })
    assert resp.status_code == 201, f"User creation failed: {resp.json()}"

    response = client.post("/access-token", data={
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 200, f"Login failed: {response.json()}"
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
