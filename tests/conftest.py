import os
import tempfile

# Must be set before the app is imported, so tests never touch your real database
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["LLM_API_KEY"] = ""
os.environ["ADMIN_PASSWORD"] = "Admin@123"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def login(client):
    def headers(username: str, password: str = "Pass@123") -> dict:
        response = client.post("/auth/login", json={"username": username, "password": password})
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return headers
